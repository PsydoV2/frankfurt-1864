"""Rechnet Himmelslicht und Reflexlicht der Sonne je Eckpunkt mit Cycles vor.
Die direkte Sonne kommt im Browser live dazu (scharfe Schatten)."""
import bpy, numpy as np, math, os
FARBE = dict(schiefer=(.1, .105, .12), schieferwand=(.12, .125, .14), pflaster=(.2, .19, .17), platten=(.26, .24, .21), sandstein=(.36, .22, .17), sandstein_dunkel=(.25, .16, .13), wasser=(.05, .07, .07), dunkel=(.02, .02, .02),
             fenster=(.12, .12, .12), laden=(.05, .05, .05), kirche=(.05, .05, .06), tor=(.12, .08, .05), tor2=(.06, .09, .07), balken=(.12, .09, .07), schuppen=(.07, .075, .085), schuppenwand=(.07, .075, .085), werkstein=(.28, .18, .14), quader_hell=(.5, .45, .38), sandplatten=(.2, .15, .12), kalk_rot=(.24, .1, .07), kalk_ocker=(.55, .42, .24), innen=(.03, .025, .02), zimmer=(.12, .12, .12), scheibe=(.05, .05, .05), schild=(.05, .04, .04),
             lack_braun=(.09, .05, .03), lack_tuer=(.13, .07, .04), lack_gruen=(.1, .14, .1), lack_schnitz=(.22, .13, .07), lack_rotbraun=(.2, .11, .07), engel=(.2, .12, .06), laub=(.06, .12, .03), blei=(.15, .16, .16), sack=(.35, .26, .13), eisen=(.03, .03, .03), ziegel=(.3, .15, .1))
ABSTAND = .3
SONNE = (235, 42)   # Azimut, Hoehe: Sommernachmittag; gleicher Wert in web/src/main.js

def backen(teile, proben=int(os.environ.get('PROBEN', 12))):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = proben
    sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 3; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False
    namen = list(teile); off = np.cumsum([0] + [len(teile[m]['P']) for m in namen]); P = np.vstack([teile[m]['P'] for m in namen]); I = np.vstack([teile[m]['I'] + o for m, o in zip(namen, off)])
    me = bpy.data.meshes.new('stadt'); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype('f4').ravel()); me.loops.add(len(I) * 3); me.loops.foreach_set('vertex_index', I.astype('i4').ravel())
    me.polygons.add(len(I)); me.polygons.foreach_set('loop_start', np.arange(0, len(I) * 3, 3, dtype='i4'))
    for m in namen:
        mt = bpy.data.materials.new(m); mt.use_nodes = True; b = next(n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*FARBE.get(m, (.55, .5, .42)), 1); b.inputs['Roughness'].default_value = 1; me.materials.append(mt)
    me.polygons.foreach_set('material_index', np.repeat(np.arange(len(namen)), [len(teile[m]['I']) for m in namen]).astype('i4')); me.update(calc_edges=True)
    o = bpy.data.objects.new('stadt', me); sc.collection.objects.link(o)
    # Messpunkte: je Eckpunkt ein winziges Dreieck, 30 cm vor der Flaeche und etwas zur Flaechenmitte gerueckt.
    # So liegt kein Messpunkt in Gesimsen oder Nachbarbauteilen (sonst schwarze Schlieren auf der Wand).
    NN = np.vstack([teile[m]['N'] for m in namen]); cen = P[I].mean(1); z = np.bincount(I.ravel(), minlength=len(P)).clip(1)
    mit = np.stack([np.bincount(I.ravel(), np.repeat(cen[:, k], 3), len(P)) for k in range(3)], 1) / z[:, None]; mit[np.bincount(I.ravel(), minlength=len(P)) == 0] = 0
    Q = P + (mit - P) * .25 + NN * ABSTAND; h = np.where(np.abs(NN[:, 2:3]) < .9, [[0., 0., 1.]], [[1., 0., 0.]]); t1 = np.cross(h, NN); t1 /= np.linalg.norm(t1, axis=1, keepdims=True).clip(1e-9); t2 = np.cross(NN, t1)
    V = np.stack([Q + .01 * t1, Q - .005 * t1 + .0087 * t2, Q - .005 * t1 - .0087 * t2], 1).reshape(-1, 3); pm = bpy.data.meshes.new('mess'); n = len(P)
    pm.vertices.add(3 * n); pm.vertices.foreach_set('co', V.astype('f4').ravel()); pm.loops.add(3 * n); pm.loops.foreach_set('vertex_index', np.arange(3 * n, dtype='i4')); pm.polygons.add(n); pm.polygons.foreach_set('loop_start', np.arange(0, 3 * n, 3, dtype='i4'))
    pm.update(calc_edges=True); at = pm.color_attributes.new('licht', 'FLOAT_COLOR', 'CORNER'); pm.color_attributes.active_color = at; mt = bpy.data.materials.new('mess'); mt.use_nodes = True; pm.materials.append(mt)
    q = bpy.data.objects.new('mess', pm); sc.collection.objects.link(q); q.visible_diffuse = q.visible_glossy = q.visible_shadow = q.visible_transmission = False; bpy.context.view_layer.objects.active = q; q.select_set(True)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.62, .78, 1.0, 1)
    l = bpy.data.lights.new('s', 'SUN'); l.color = (1, .9, .74); s = bpy.data.objects.new('s', l); sc.collection.objects.link(s); az, el = map(math.radians, SONNE); s.rotation_euler = (math.pi / 2 - el, 0, math.pi - az)
    sc.render.bake.use_pass_color = False; sc.render.bake.target = 'VERTEX_COLORS'; ges = 0
    for himmel, sonne, filt in ((1.0, 0.0, {'DIRECT', 'INDIRECT'}), (0.0, 3.6, {'INDIRECT'})):
        bg.inputs[1].default_value = himmel; l.energy = sonne; bpy.ops.object.bake(type='DIFFUSE', pass_filter=filt, target='VERTEX_COLORS')
        c = np.empty(n * 12, 'f4'); at.data.foreach_get('color', c); ges = ges + c.reshape(n, 3, 4)[:, :, :3].mean(1)
    ges = np.maximum(ges, .026)
    # Eckpunkte am selben Ort und mit gleicher Richtung teilen sich das Licht: keine Kanten zwischen Wandkacheln
    k = np.c_[np.round(P, 2), np.round(NN, 1) + 0., np.repeat(np.arange(len(namen)), np.diff(off))].astype('f4'); _, gr = np.unique(k, axis=0, return_inverse=True); gr = gr.ravel(); an = np.bincount(gr); ges = np.stack([np.bincount(gr, ges[:, c]) / an for c in range(3)], 1)[gr]
    print('Licht mittel', ges.mean(0).round(3), 'max', ges.max().round(2))
    for k, m in enumerate(namen): teile[m]['C'] = ges[off[k]:off[k + 1]]
