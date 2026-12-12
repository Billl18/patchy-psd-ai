// Modular Optional Helper Toolkit for Patchy Text Effects (`include("../scripts/text_effect_kit.js")`)
// All helpers explicitly place created root layers/groups at the top of root bottom-to-top
// so callers simply compose bottom -> top and call `TEKit.keepMasterOnTop(doc, masterSO)` at the end.

var TEKit = (function () {
  function _paintSpec(paint) {
    if (typeof paint === "string") {
      return { type: "solid", color: paint };
    }
    return paint;
  }

  function _intoGroup(doc, group, layer) {
    doc.moveLayers([layer], { parentId: group.id });
    return layer;
  }

  function _toRootTop(doc, layer) {
    doc.moveLayers([layer], { parentId: null });
    return layer;
  }

  function _makeBlackOutside(doc, group, color) {
    var black = doc.addFillLayer("[AUTO] Black Outside", color || "#000000");
    black.blendMode = "normal";
    black.opacity = 100;
    doc.moveLayers([black], { parentId: group.id });
    return black;
  }

  function _makeGradientPaint(stops, opts) {
    opts = opts || {};
    var colorStops = [];
    var alphaStops = [];
    for (var i = 0; i < stops.length; i++) {
      var st = stops[i];
      colorStops.push({ position: st.position, color: st.color });
      alphaStops.push({ position: st.position, opacity: st.opacity !== undefined ? st.opacity : 1 });
    }
    return {
      type: "gradient",
      gradient: {
        type: opts.type || "linear",
        angle: opts.angle !== undefined ? opts.angle : 90,
        scale: opts.scale !== undefined ? opts.scale : 1.0,
        colorStops: colorStops,
        alphaStops: alphaStops
      }
    };
  }

  /**
   * Create 1:1 transparent Smart Object source PSD (`Edit_Text_Here.psd`) centered & hero-fitted cleanly.
   */
  function createSourceSO(soPath, docW, docH, text, opts) {
    opts = opts || {};
    var soDoc = app.newDocument(docW, docH, { name: "Edit_Text_Here" });
    var bgLayers = soDoc.layers.slice();

    var fontName = opts.font || "Montserrat";
    var baseSize = opts.size || Math.round(docH * 0.28);
    var bold = opts.bold !== undefined ? !!opts.bold : true;
    var italic = !!opts.italic;
    var align = opts.align || "center";

    var txt = soDoc.addTextLayer(text, {
      font: fontName,
      size: baseSize,
      color: "#FFFFFF",
      bold: bold,
      italic: italic,
      align: align
    });

    for (var i = 0; i < bgLayers.length; i++) {
      if (bgLayers[i].id !== txt.id) {
        bgLayers[i].remove();
      }
    }

    var tb = txt.bounds;
    if (opts.autoFit !== false && tb && tb.width > 0 && tb.height > 0) {
      var maxW = docW * (opts.targetWidthRatio || 0.72);
      var maxH = docH * (opts.targetHeightRatio || 0.46);
      var fitScale = Math.min(maxW / tb.width, maxH / tb.height);
      if (fitScale < 0.96 || fitScale > 1.08) {
        var newSize = Math.max(24, Math.round(baseSize * fitScale));
        txt.remove();
        txt = soDoc.addTextLayer(text, {
          font: fontName,
          size: newSize,
          color: "#FFFFFF",
          bold: bold,
          italic: italic,
          align: align
        });
        tb = txt.bounds;
      }
    }

    if (tb && tb.width > 0 && tb.height > 0) {
      txt.moveTo((docW - tb.width) / 2, (docH - tb.height) / 2);
    }
    soDoc.saveAs(soPath);
    soDoc.close();
    return soPath;
  }

  /**
   * Embed 1:1 Smart Object at (0,0) as top-most green linked controller.
   */
  function placeMasterSO(doc, soPath, opts) {
    opts = opts || {};
    var so = doc.addSmartObject(soPath, {
      linked: false,
      x: 0,
      y: 0,
      width: doc.width,
      height: doc.height,
      name: opts.name || "[DOUBLE-CLICK] EDIT TEXT HERE"
    });
    so.colorLabel = "green";
    so.blendMode = "multiply";
    so.opacity = 100;
    so.linkGroup = opts.linkGroup || 1;
    return so;
  }

  /**
   * Keep `[DOUBLE-CLICK] EDIT TEXT HERE` as root row #1 (top-most layer).
   */
  function keepMasterOnTop(doc, masterSO) {
    if (masterSO) {
      doc.moveLayers([masterSO], { parentId: null });
    }
    return masterSO;
  }

  /**
   * Studio backdrop with base gradient/solid + wide radial studio glow (never a tiny dot).
   */
  function addStudioBackdrop(doc, opts) {
    opts = opts || {};
    var grp = doc.addGroup(opts.groupName || "Background & Studio Glow");

    var basePaint = opts.basePaint || {
      type: "gradient",
      gradient: {
        type: "radial",
        scale: 1.35,
        colorStops: [
          { position: 0, color: opts.centerBg || "#1E100C" },
          { position: 1, color: opts.edgeBg || "#0A0708" }
        ],
        alphaStops: [
          { position: 0, opacity: 1 },
          { position: 1, opacity: 1 }
        ]
      }
    };
    var baseLayer = doc.addFillLayer("[COLOR] Background Fill (Double-Click Box)", basePaint);
    baseLayer.colorLabel = "orange";
    baseLayer.blendMode = "normal";
    _intoGroup(doc, grp, baseLayer);

    if (opts.glowColor) {
      var glow = doc.addFillLayer("Ambient Studio Glow", {
        type: "gradient",
        gradient: {
          type: "radial",
          scale: opts.glowScale || 0.85,
          colorStops: [
            { position: 0, color: opts.glowColor },
            { position: 0.65, color: opts.glowMidColor || opts.glowColor },
            { position: 1, color: "#000000" }
          ],
          alphaStops: [
            { position: 0, opacity: 1 },
            { position: 0.65, opacity: 0.35 },
            { position: 1, opacity: 0 }
          ]
        }
      });
      glow.blendMode = opts.glowBlend || "screen";
      glow.opacity = opts.glowOpacity !== undefined ? opts.glowOpacity : 55;
      _intoGroup(doc, grp, glow);
    }

    _toRootTop(doc, grp);
    return grp;
  }

  /**
   * Soft grounded Drop Shadow beneath 3D extrusion.
   */
  function addDropShadow(doc, masterSO, opts) {
    opts = opts || {};
    var linkId = opts.linkGroup || 1;
    var sh = masterSO.duplicate();
    sh.name = opts.name || "[AUTO] Drop Shadow (Do Not Edit)";
    sh.moveTo(opts.dx !== undefined ? opts.dx : 18, opts.dy !== undefined ? opts.dy : 48);
    sh.blendMode = "subtract";
    sh.opacity = opts.opacity !== undefined ? opts.opacity : 82;
    sh.linkGroup = linkId;
    sh.addSmartFilter("patchy.filters.gaussian_blur", { radius: opts.blur !== undefined ? opts.blur : 42 });
    _toRootTop(doc, sh);
    return sh;
  }

  /**
   * Multi-step shaded 3D extrusion using Black-Knockout Stencil + multi-stop shaded depth wall + optional outer rim.
   */
  function addShadedExtrusion(doc, masterSO, opts) {
    opts = opts || {};
    var linkId = opts.linkGroup || 1;
    var steps = opts.steps || 34;
    var totalDx = opts.dx !== undefined ? opts.dx : Math.round(doc.height * 0.015);
    var totalDy = opts.dy !== undefined ? opts.dy : Math.round(doc.height * 0.036);

    var outerRimGroup = null;
    if (opts.outerRimRadius && opts.outerRimRadius > 0) {
      outerRimGroup = doc.addGroup(opts.outerRimGroupName || "Extrusion Outer Border");
      outerRimGroup.blendMode = "lighten";
      outerRimGroup.colorLabel = "orange";
      _toRootTop(doc, outerRimGroup);

      var rStencil = doc.addGroup("[AUTO] Outer Border Stencil (Do Not Edit)");
      rStencil.blendMode = "normal";
      _intoGroup(doc, outerRimGroup, rStencil);
      _makeBlackOutside(doc, rStencil, "#000000");

      var rRad = opts.outerRimRadius;
      var rDirs = 8;
      var rStepSamples = Math.min(steps, 10);
      for (var rs = rStepSamples; rs >= 1; rs--) {
        var rt = rs / rStepSamples;
        var baseOx = totalDx * rt;
        var baseOy = totalDy * rt;
        for (var rd = 0; rd < rDirs; rd++) {
          var ra = (Math.PI * 2 * rd) / rDirs;
          var rc = masterSO.duplicate();
          rc.moveTo(baseOx + Math.cos(ra) * rRad, baseOy + Math.sin(ra) * rRad);
          rc.blendMode = "lighten";
          rc.opacity = 100;
          rc.linkGroup = linkId;
          _intoGroup(doc, rStencil, rc);
        }
      }

      var rPaint = opts.outerRimPaint || _paintSpec(opts.outerRimColor || "#0F172A");
      var rColor = doc.addFillLayer("[COLOR] Extrusion Border Color (Double-Click Box)", rPaint);
      rColor.blendMode = "multiply";
      rColor.colorLabel = "orange";
      _intoGroup(doc, outerRimGroup, rColor);
    }

    var extGroup = doc.addGroup(opts.groupName || "3D Extrusion");
    extGroup.blendMode = "lighten";
    extGroup.colorLabel = "orange";
    _toRootTop(doc, extGroup);

    var stencil = doc.addGroup("[AUTO] Stencil Mask (Do Not Edit)");
    stencil.blendMode = "normal";
    _intoGroup(doc, extGroup, stencil);
    _makeBlackOutside(doc, stencil, "#000000");

    for (var s = steps; s >= 1; s--) {
      var t = s / steps;
      var c = masterSO.duplicate();
      c.moveTo(totalDx * t, totalDy * t);
      c.blendMode = "lighten";
      c.opacity = 100;
      c.linkGroup = linkId;
      _intoGroup(doc, stencil, c);
    }

    var extPaint = opts.paint || (Array.isArray(opts.stops) && opts.stops.length >= 2
      ? _makeGradientPaint(opts.stops, { angle: opts.angle !== undefined ? opts.angle : 115 })
      : _makeGradientPaint([
          { position: 0, color: opts.topColor || "#991B1B" },
          { position: 0.55, color: opts.midColor || opts.bottomColor || "#581111" },
          { position: 1, color: opts.bottomColor || "#3B0708" }
        ], { angle: opts.angle !== undefined ? opts.angle : 115 }));
    var colorLayer = doc.addFillLayer("[COLOR] 3D Extrusion Color (Double-Click Box)", _paintSpec(extPaint));
    colorLayer.blendMode = "multiply";
    colorLayer.colorLabel = "orange";
    _intoGroup(doc, extGroup, colorLayer);

    var cut = null;
    if (opts.cutoutFront !== false) {
      cut = masterSO.duplicate();
      cut.name = "[AUTO] Extrusion Front Cutout (Do Not Edit)";
      cut.moveTo(0, 0);
      cut.blendMode = "subtract";
      cut.opacity = 100;
      cut.linkGroup = linkId;
      _toRootTop(doc, cut);
    }
    return { extrusionGroup: extGroup, outerRimGroup: outerRimGroup, frontCutout: cut, colorLayer: colorLayer, stencilGroup: stencil };
  }

  /**
   * True 360-degree radial Rim / Bevel outline wrapping every outer edge & inner letter counter!
   */
  function addRadialRim360(doc, masterSO, opts) {
    opts = opts || {};
    var linkId = opts.linkGroup || 1;
    var radius = opts.radius !== undefined ? opts.radius : 13;
    var dirs = opts.directions || 16;
    var shiftX = opts.shiftX || 0;
    var shiftY = opts.shiftY || 0;

    var rimGroup = doc.addGroup(opts.groupName || "Metallic Rim Outline");
    rimGroup.blendMode = opts.blendMode || "lighten";
    rimGroup.colorLabel = "orange";
    _toRootTop(doc, rimGroup);

    var stencil = doc.addGroup("[AUTO] Stencil Mask (Do Not Edit)");
    stencil.blendMode = "normal";
    _intoGroup(doc, rimGroup, stencil);
    _makeBlackOutside(doc, stencil, "#000000");

    for (var i = 0; i < dirs; i++) {
      var a = (Math.PI * 2 * i) / dirs;
      var ox = shiftX + Math.cos(a) * radius;
      var oy = shiftY + Math.sin(a) * radius;
      var c = masterSO.duplicate();
      c.moveTo(ox, oy);
      c.blendMode = "lighten";
      c.opacity = 100;
      c.linkGroup = linkId;
      _intoGroup(doc, stencil, c);
    }

    var rimPaint = opts.paint || (Array.isArray(opts.stops) && opts.stops.length >= 2
      ? _makeGradientPaint(opts.stops, { angle: opts.angle !== undefined ? opts.angle : 125 })
      : _makeGradientPaint([
          { position: 0, color: opts.topColor || "#FFF6C2" },
          { position: 0.45, color: opts.midColor || "#FBBF24" },
          { position: 1, color: opts.bottomColor || "#92400E" }
        ], { angle: opts.angle !== undefined ? opts.angle : 125 }));
    var colorLayer = doc.addFillLayer("[COLOR] Rim Bevel Color (Double-Click Box)", _paintSpec(rimPaint));
    colorLayer.blendMode = "multiply";
    colorLayer.colorLabel = "orange";
    _intoGroup(doc, rimGroup, colorLayer);

    // Optional inner crease cutout on top of rimGroup so bevel separates crisply from hero face
    var crease = null;
    if (opts.innerCrease !== false) {
      crease = masterSO.duplicate();
      crease.name = "[AUTO] Inner Rim Crease Cutout (Do Not Edit)";
      crease.moveTo(opts.creaseDx !== undefined ? opts.creaseDx : 0, opts.creaseDy !== undefined ? opts.creaseDy : 0);
      crease.blendMode = "subtract";
      crease.opacity = opts.creaseOpacity !== undefined ? opts.creaseOpacity : 88;
      crease.linkGroup = linkId;
      _toRootTop(doc, crease);
    }

    return { rimGroup: rimGroup, colorLayer: colorLayer, stencilGroup: stencil, innerCrease: crease };
  }

  /**
   * Saturated Hero Text Face with stencil knockout + leak-proof curved specular gloss.
   */
  function addTextFace(doc, masterSO, opts) {
    opts = opts || {};
    var linkId = opts.linkGroup || 1;

    var faceCutout = masterSO.duplicate();
    faceCutout.name = "[AUTO] Face Cutout (Do Not Edit)";
    faceCutout.moveTo(0, 0);
    faceCutout.blendMode = "subtract";
    faceCutout.opacity = 100;
    faceCutout.linkGroup = linkId;
    _toRootTop(doc, faceCutout);

    var faceGroup = doc.addGroup(opts.groupName || "Hero Text Face");
    faceGroup.blendMode = opts.blendMode || "lighten";
    faceGroup.colorLabel = "orange";
    _toRootTop(doc, faceGroup);

    var stencil = doc.addGroup("[AUTO] Stencil Mask (Do Not Edit)");
    stencil.blendMode = "normal";
    _intoGroup(doc, faceGroup, stencil);
    _makeBlackOutside(doc, stencil, "#000000");

    var core = masterSO.duplicate();
    core.moveTo(0, 0);
    core.blendMode = "lighten";
    core.opacity = 100;
    core.linkGroup = linkId;
    _intoGroup(doc, stencil, core);

    var facePaint = opts.paint || (Array.isArray(opts.stops) && opts.stops.length >= 2
      ? _makeGradientPaint(opts.stops, { angle: opts.angle !== undefined ? opts.angle : 90 })
      : _makeGradientPaint([
          { position: 0, color: opts.topColor || "#FFB800" },
          { position: 0.55, color: opts.midColor || "#FF5A00" },
          { position: 1, color: opts.bottomColor || "#C81E00" }
        ], { angle: opts.angle !== undefined ? opts.angle : 90 }));

    var colorLayer = doc.addFillLayer("[COLOR] Text Face Color (Double-Click Box)", _paintSpec(facePaint));
    colorLayer.blendMode = "multiply";
    colorLayer.colorLabel = "orange";
    _intoGroup(doc, faceGroup, colorLayer);

    // Leak-proof curved specular highlight group (`screen`):
    // Bottom = Black Canvas (#000000), Middle = Curved Highlight Shape (normal @ opacity%), Top = Gloss Stencil (`multiply`)!
    var glossGroup = null;
    if (opts.gloss !== false) {
      glossGroup = doc.addGroup("Specular Face Gloss");
      glossGroup.blendMode = "screen";
      _toRootTop(doc, glossGroup);

      var gBlackBase = doc.addFillLayer("[AUTO] Gloss Base Black", "#000000");
      gBlackBase.blendMode = "normal";
      _intoGroup(doc, glossGroup, gBlackBase);

      var w = doc.width;
      var h = doc.height;
      var yMid = h * (opts.glossCutY !== undefined ? opts.glossCutY : 0.49);
      var sheen = doc.addShape("Specular Highlight Sweep", {
        type: "path",
        path: {
          subpaths: [{
            closed: true,
            operation: "unite",
            group: 0,
            anchors: [
              { x: -100, y: -100 },
              { x: w + 100, y: -100 },
              { x: w + 100, y: yMid - h * 0.04 },
              { x: w * 0.55, y: yMid + h * 0.03, inX: w * 0.80, inY: yMid - h * 0.01, outX: w * 0.30, outY: yMid + h * 0.06, smooth: true },
              { x: -100, y: yMid - h * 0.01 }
            ]
          }]
        }
      }, {
        fill: {
          type: "gradient",
          gradient: {
            type: "linear",
            angle: 95,
            colorStops: [
              { position: 0, color: "#FFFFFF" },
              { position: 1, color: "#FFE8A3" }
            ],
            alphaStops: [
              { position: 0, opacity: 0.70 },
              { position: 1, opacity: 1.0 }
            ]
          }
        }
      });
      sheen.blendMode = "normal";
      sheen.opacity = opts.glossOpacity !== undefined ? opts.glossOpacity : 32;
      _intoGroup(doc, glossGroup, sheen);

      var gStencil = doc.addGroup("[AUTO] Gloss Stencil (Do Not Edit)");
      gStencil.blendMode = "multiply";
      _intoGroup(doc, glossGroup, gStencil);
      _makeBlackOutside(doc, gStencil, "#000000");

      var gSO = masterSO.duplicate();
      gSO.moveTo(0, 0);
      gSO.blendMode = "lighten";
      gSO.opacity = 100;
      gSO.linkGroup = linkId;
      _intoGroup(doc, gStencil, gSO);
    }

    return { faceGroup: faceGroup, faceCutout: faceCutout, glossGroup: glossGroup, colorLayer: colorLayer, stencilGroup: stencil };
  }

  /**
   * Leak-proof Inner Bevel / Pillow Depth (`multiply`) strictly clipped inside `masterSO` silhouette.
   */
  function addInnerBevelShadow(doc, masterSO, opts) {
    opts = opts || {};
    var linkId = opts.linkGroup || 1;
    var shGroup = doc.addGroup(opts.groupName || "Inner Bevel Depth");
    shGroup.blendMode = opts.blendMode || "multiply";
    shGroup.opacity = opts.opacity !== undefined ? opts.opacity : 48;
    _toRootTop(doc, shGroup);

    var whiteBase = doc.addFillLayer("[AUTO] Inner Shadow Base White", "#FFFFFF");
    whiteBase.blendMode = "normal";
    _intoGroup(doc, shGroup, whiteBase);

    var cut = masterSO.duplicate();
    cut.moveTo(0, 0);
    cut.blendMode = "subtract";
    cut.opacity = 100;
    cut.linkGroup = linkId;
    _intoGroup(doc, shGroup, cut);

    var innerMask = masterSO.duplicate();
    innerMask.moveTo(opts.dx !== undefined ? opts.dx : -6, opts.dy !== undefined ? opts.dy : -8);
    innerMask.blendMode = "lighten";
    innerMask.opacity = 100;
    innerMask.linkGroup = linkId;
    var blurVal = opts.blur !== undefined ? opts.blur : 12;
    if (blurVal > 0) {
      innerMask.addSmartFilter("patchy.filters.gaussian_blur", { radius: blurVal });
    }
    _intoGroup(doc, shGroup, innerMask);
    return shGroup;
  }

  /**
   * Leak-proof crisp Inner Bevel Highlight (`screen`) along top-left / edge inner rim.
   */
  function addInnerBevelHighlight(doc, masterSO, opts) {
    opts = opts || {};
    var linkId = opts.linkGroup || 1;
    var hiGroup = doc.addGroup(opts.groupName || "Inner Bevel Highlight");
    hiGroup.blendMode = opts.blendMode || "screen";
    hiGroup.opacity = opts.opacity !== undefined ? opts.opacity : 52;
    _toRootTop(doc, hiGroup);

    var blackBase = doc.addFillLayer("[AUTO] Inner Highlight Base Black", "#000000");
    blackBase.blendMode = "normal";
    _intoGroup(doc, hiGroup, blackBase);

    var core = masterSO.duplicate();
    core.moveTo(0, 0);
    core.blendMode = "lighten";
    core.opacity = 100;
    core.linkGroup = linkId;
    _intoGroup(doc, hiGroup, core);

    var innerCut = masterSO.duplicate();
    innerCut.moveTo(opts.dx !== undefined ? opts.dx : 5, opts.dy !== undefined ? opts.dy : 7);
    innerCut.blendMode = "subtract";
    innerCut.opacity = 100;
    innerCut.linkGroup = linkId;
    if ((opts.blur || 0) > 0) {
      innerCut.addSmartFilter("patchy.filters.gaussian_blur", { radius: opts.blur });
    }
    _intoGroup(doc, hiGroup, innerCut);

    if (opts.color && opts.color.toUpperCase() !== "#FFFFFF") {
      var tint = doc.addFillLayer("Inner Highlight Tint", _paintSpec(opts.color));
      tint.blendMode = "multiply";
      _intoGroup(doc, hiGroup, tint);
    }
    return hiGroup;
  }

  /**
   * Radial Starburst Light Rays backdrop for dramatic commercial separation.
   */
  function addLightRays(doc, opts) {
    opts = opts || {};
    var cx = opts.cx !== undefined ? opts.cx : doc.width * 0.5;
    var cy = opts.cy !== undefined ? opts.cy : doc.height * 0.5;
    var radius = opts.radius !== undefined ? opts.radius : Math.max(doc.width, doc.height) * 0.62;
    var rayCol = opts.color || "#FFE89E";

    var rays = doc.addShape(opts.name || "Atmospheric Light Rays", {
      type: "polygon",
      cx: cx,
      cy: cy,
      radius: radius,
      sides: opts.sides || 26,
      starInset: opts.inset !== undefined ? opts.inset : 84,
      angle: opts.angle !== undefined ? opts.angle : -90
    }, {
      fill: {
        type: "gradient",
        gradient: {
          type: "radial",
          scale: 0.95,
          colorStops: [
            { position: 0, color: rayCol },
            { position: 0.5, color: rayCol },
            { position: 1, color: "#000000" }
          ],
          alphaStops: [
            { position: 0, opacity: 1.0 },
            { position: 0.45, opacity: 0.55 },
            { position: 1, opacity: 0.0 }
          ]
        }
      }
    });
    rays.blendMode = opts.blendMode || "screen";
    rays.opacity = opts.opacity !== undefined ? opts.opacity : 32;
    var rayBlur = opts.blur !== undefined ? opts.blur : 28;
    if (rayBlur > 0 && typeof rays.updateShape === "function") {
      try { rays.updateShape({ feather: rayBlur }); } catch (_) {}
    }
    _toRootTop(doc, rays);
    return rays;
  }

  /**
   * Vector 4-point Specular Star Glint with soft optical halo placed cleanly over corner bevels.
   */
  function addSparkle(doc, x, y, opts) {
    opts = opts || {};
    var r = opts.radius !== undefined ? opts.radius : Math.round(doc.height * 0.045);
    var col = opts.color || "#FFFFFF";
    var grp = doc.addGroup(opts.name || "Specular Glint");
    grp.blendMode = opts.blendMode || "screen";
    grp.opacity = opts.opacity !== undefined ? opts.opacity : 92;
    _toRootTop(doc, grp);

    var hr = r * 0.55;
    var halo = doc.addShape("Glint Halo", {
      type: "ellipse",
      x: x - hr,
      y: y - hr,
      width: hr * 2,
      height: hr * 2
    }, {
      fill: {
        type: "gradient",
        gradient: {
          type: "radial",
          scale: 1.0,
          colorStops: [
            { position: 0, color: col },
            { position: 0.45, color: col },
            { position: 1, color: "#000000" }
          ],
          alphaStops: [
            { position: 0, opacity: 0.85 },
            { position: 0.45, opacity: 0.25 },
            { position: 1, opacity: 0.0 }
          ]
        }
      }
    });
    halo.blendMode = "normal";
    if (typeof halo.updateShape === "function") {
      try { halo.updateShape({ feather: Math.max(4, Math.round(r * 0.18)) }); } catch (_) {}
    }
    _intoGroup(doc, grp, halo);

    var sp = doc.addShape("Glint Core", {
      type: "polygon",
      cx: x,
      cy: y,
      radius: r,
      sides: 4,
      starInset: opts.inset !== undefined ? opts.inset : 88,
      angle: opts.angle !== undefined ? opts.angle : 0
    }, {
      fill: { type: "solid", color: col }
    });
    sp.blendMode = "normal";
    if (typeof sp.updateShape === "function") {
      try { sp.updateShape({ feather: Math.max(1, Math.round(r * 0.03)) }); } catch (_) {}
    }
    _intoGroup(doc, grp, sp);
    return grp;
  }

  /**
   * Standard top/bottom Presentation Labels group (`"Text Effect | PSD file"` & `"Editable Text Effect .psd"`).
   */
  function addPresentationLabels(doc, opts) {
    opts = opts || {};
    var w = doc.width;
    var h = doc.height;
    var color = opts.color || "#CBD5E1";
    var fontName = opts.font || "Montserrat";
    var grp = doc.addGroup(opts.groupName || "Presentation Labels");
    _toRootTop(doc, grp);

    var topLbl = doc.addTextLayer(opts.topText || "Text Effect | PSD file", {
      font: fontName,
      size: Math.max(28, Math.round(h * 0.021)),
      color: color,
      bold: true,
      align: "center"
    });
    var tb1 = topLbl.bounds;
    if (tb1) {
      topLbl.moveTo((w - tb1.width) / 2, Math.round(h * 0.052));
    }
    _intoGroup(doc, grp, topLbl);

    var botLbl = doc.addTextLayer(opts.bottomText || "Editable Text Effect .psd", {
      font: fontName,
      size: Math.max(34, Math.round(h * 0.025)),
      color: opts.bottomColor || "#F8FAFC",
      bold: true,
      align: "center"
    });
    var tb2 = botLbl.bounds;
    if (tb2) {
      botLbl.moveTo((w - tb2.width) / 2, Math.round(h * 0.905));
    }
    _intoGroup(doc, grp, botLbl);
    return grp;
  }

  return {
    createSourceSO: createSourceSO,
    placeMasterSO: placeMasterSO,
    keepMasterOnTop: keepMasterOnTop,
    addStudioBackdrop: addStudioBackdrop,
    addLightRays: addLightRays,
    addSparkle: addSparkle,
    addDropShadow: addDropShadow,
    addShadedExtrusion: addShadedExtrusion,
    addRadialRim360: addRadialRim360,
    addTextFace: addTextFace,
    addInnerBevelShadow: addInnerBevelShadow,
    addInnerBevelHighlight: addInnerBevelHighlight,
    addPresentationLabels: addPresentationLabels
  };
})();
