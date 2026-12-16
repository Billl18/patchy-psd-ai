// Modular Lightweight Toolkit for Patchy Text Effects (`include("../scripts/text_effect_kit.js")`)
// Uses native Photoshop Layer Styles (`lfx2` via `layer.setLayerStyle`) + 1:1 Master Smart Object
// so every layer stays cleanly editable, smooth, ~10-35 MB (4K), and free of stencil-clone bloat.
// All helpers place created root layers/groups at the top bottom-to-top; call `TEKit.keepMasterOnTop(doc, masterSO)` last.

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

  function _clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, v));
  }

  function _parseHex(hex) {
    var h = String(hex || "#000000").replace("#", "").trim();
    if (h.length === 3) {
      h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    }
    var n = parseInt(h.slice(0, 6), 16);
    if (isNaN(n)) {
      return [0, 0, 0];
    }
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }

  function _lerpHex(hexA, hexB, t) {
    var a = _parseHex(hexA);
    var b = _parseHex(hexB);
    var k = _clamp(t, 0, 1);
    function to2(v) {
      var s = Math.round(v).toString(16);
      return s.length < 2 ? "0" + s : s;
    }
    return (
      "#" +
      to2(a[0] + (b[0] - a[0]) * k) +
      to2(a[1] + (b[1] - a[1]) * k) +
      to2(a[2] + (b[2] - a[2]) * k)
    );
  }

  function _makeGradientSpec(stops, opts) {
    opts = opts || {};
    var colorStops = [];
    var alphaStops = [];
    for (var i = 0; i < stops.length; i++) {
      var st = stops[i];
      colorStops.push({ position: st.position, color: st.color });
      alphaStops.push({ position: st.position, opacity: st.opacity !== undefined ? st.opacity : 1 });
    }
    return {
      type: opts.type || "linear",
      angle: opts.angle !== undefined ? opts.angle : 90,
      scale: opts.scale !== undefined ? opts.scale : 1.0,
      reverse: !!opts.reverse,
      offsetX: opts.offsetX !== undefined ? opts.offsetX : 0,
      offsetY: opts.offsetY !== undefined ? opts.offsetY : 0,
      alignWithLayer: opts.alignWithLayer !== undefined ? !!opts.alignWithLayer : true,
      colorStops: colorStops,
      alphaStops: alphaStops
    };
  }

  function _makeGradientPaint(stops, opts) {
    return { type: "gradient", gradient: _makeGradientSpec(stops, opts) };
  }

  function _angleFromDxDy(dx, dy) {
    if (Math.abs(dx) < 1e-4 && Math.abs(dy) < 1e-4) {
      return 120;
    }
    return 180 - (Math.atan2(dy, dx) * 180) / Math.PI;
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
   * Uses `opacity = 0, normal` so editing/recoloring artwork inside the SO never bleeds ink onto bevels below.
   */
  function placeMasterSO(doc, soPath, opts) {
    opts = opts || {};
    var so = doc.addSmartObject(soPath, {
      linked: false,
      x: 0,
      y: 0,
      width: doc.width,
      height: doc.height,
      name: opts.name || "Place your design here (Double click to edit)"
    });
    so.colorLabel = opts.colorLabel || "blue";
    so.blendMode = opts.blendMode || "normal";
    so.opacity = opts.opacity !== undefined ? opts.opacity : 0;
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
   * Clone `masterSO` with `opacity = 100`, `blendMode`, `linkGroup`, `moveTo(dx, dy)`, and optional `fillOpacity` + `layerStyle`.
   */
  function addStyledPass(doc, masterSO, opts) {
    opts = opts || {};
    var layer = masterSO.duplicate();
    layer.name = opts.name || "Styled Effect Pass";
    layer.opacity = opts.opacity !== undefined ? opts.opacity : 100;
    layer.blendMode = opts.blendMode || "normal";
    if (opts.fillOpacity !== undefined) {
      layer.fillOpacity = opts.fillOpacity;
    }
    if (opts.colorLabel) {
      layer.colorLabel = opts.colorLabel;
    }
    layer.linkGroup = opts.linkGroup || 1;
    if (opts.dx || opts.dy) {
      layer.moveTo(opts.dx || 0, opts.dy || 0);
    }
    if (opts.layerStyle) {
      layer.setLayerStyle(opts.layerStyle);
    }
    if (opts.parentGroup) {
      _intoGroup(doc, opts.parentGroup, layer);
    } else {
      _toRootTop(doc, layer);
    }
    return layer;
  }

  /**
   * Studio backdrop with base gradient/solid + wide radial studio glow.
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
    var baseLayer = doc.addFillLayer(opts.colorLayerName || "Color Background", basePaint);
    baseLayer.colorLabel = opts.colorLabel || "blue";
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
   * Native Photoshop Multi Drop Shadow (`1` SO layer, zero gaussian-blur duplicate bloat).
   */
  function addDropShadow(doc, masterSO, opts) {
    opts = opts || {};
    var shadows = opts.shadows;
    if (!Array.isArray(shadows) || shadows.length === 0) {
      var dx = opts.dx !== undefined ? opts.dx : Math.round(doc.height * 0.012);
      var dy = opts.dy !== undefined ? opts.dy : Math.round(doc.height * 0.032);
      var dist = opts.distance !== undefined ? opts.distance : Math.hypot(dx, dy);
      var ang = opts.angle !== undefined ? opts.angle : _angleFromDxDy(dx, dy);
      shadows = [
        {
          enabled: true,
          blendMode: "multiply",
          color: opts.color || "#000000",
          opacity: opts.opacity !== undefined ? opts.opacity : 75,
          angle: ang,
          distance: dist,
          spread: opts.spread !== undefined ? opts.spread : 0,
          size: opts.size !== undefined ? opts.size : (opts.blur !== undefined ? opts.blur : Math.round(doc.height * 0.042)),
          layerConceals: opts.layerConceals !== undefined ? !!opts.layerConceals : false
        }
      ];
    }

    var strokeSpec = opts.strokeSize > 0
      ? [{ enabled: true, size: opts.strokeSize, position: "outside", color: opts.strokeColor || "#000000", opacity: 100 }]
      : [];

    return addStyledPass(doc, masterSO, {
      name: opts.name || "3D Drop Shadow",
      dx: opts.baseDx || 0,
      dy: opts.baseDy || 0,
      fillOpacity: opts.fillOpacity !== undefined ? opts.fillOpacity : 0,
      opacity: 100,
      linkGroup: opts.linkGroup || 1,
      layerStyle: {
        dropShadows: shadows,
        strokes: strokeSpec
      }
    });
  }

  /**
   * Photoshop-Safe Sticker / Multi-Layer Outer Contour (`<= 18` SO clones or `1` SO if no extrusion shift).
   * Safe in Photoshop AND 15x faster in Patchy: slices inside the group carry ONLY `colorOverlays` (zero child
   * `Outside Stroke`), while `strokes` (`Outside`) + `dropShadows` sit once on `contourGroup`.
   */
  function addStickerContour(doc, masterSO, opts) {
    opts = opts || {};
    var linkId = opts.linkGroup || 1;
    var startDx = opts.startDx || 0;
    var startDy = opts.startDy || 0;
    var totalDx = opts.dx !== undefined ? opts.dx : 0;
    var totalDy = opts.dy !== undefined ? opts.dy : 0;
    var hasShift = Math.abs(totalDx) > 0.5 || Math.abs(totalDy) > 0.5;
    var steps = hasShift ? _clamp(Math.round(opts.steps || 18), 4, 36) : 1;
    var contourColor = opts.color || opts.stickerColor || "#FFFFFF";
    var totalRadius = opts.totalRadius !== undefined
      ? opts.totalRadius
      : ((opts.innerStrokeSize || 0) + (opts.size !== undefined ? opts.size : (opts.stickerSize || 24)));

    var strokeSpec = {
      enabled: true,
      size: totalRadius,
      position: "outside",
      color: contourColor,
      opacity: opts.opacity !== undefined ? opts.opacity : 100
    };
    var shadowOpt = opts.dropShadow || opts.dropShadows || opts.shadows;

    if (!hasShift) {
      var singleStyle = {
        colorOverlays: [{ enabled: true, color: contourColor, opacity: 100, blendMode: "normal" }],
        strokes: [strokeSpec]
      };
      if (shadowOpt) {
        singleStyle.dropShadows = Array.isArray(shadowOpt) ? shadowOpt : [shadowOpt];
      }
      return addStyledPass(doc, masterSO, {
        name: opts.groupName || opts.name || "Sticker Outer Contour",
        dx: startDx,
        dy: startDy,
        opacity: 100,
        colorLabel: opts.colorLabel || "blue",
        linkGroup: linkId,
        layerStyle: singleStyle
      });
    }

    var contourGroup = doc.addGroup(opts.groupName || "Sticker Outer Contour");
    contourGroup.blendMode = "normal";
    contourGroup.colorLabel = opts.colorLabel || "blue";
    _toRootTop(doc, contourGroup);

    var sliceStyle = {
      colorOverlays: [{ enabled: true, color: contourColor, opacity: 100, blendMode: "normal" }]
    };
    for (var s = steps; s >= 1; s--) {
      var t = s / steps;
      addStyledPass(doc, masterSO, {
        name: "Contour Step " + s,
        dx: startDx + totalDx * t,
        dy: startDy + totalDy * t,
        opacity: 100,
        linkGroup: linkId,
        parentGroup: contourGroup,
        layerStyle: sliceStyle
      });
    }
    addStyledPass(doc, masterSO, {
      name: "Contour Front Anchor",
      dx: startDx,
      dy: startDy,
      opacity: 100,
      linkGroup: linkId,
      parentGroup: contourGroup,
      layerStyle: sliceStyle
    });

    var grpStyle = { strokes: [strokeSpec] };
    if (shadowOpt) {
      grpStyle.dropShadows = Array.isArray(shadowOpt) ? shadowOpt : [shadowOpt];
    }
    contourGroup.setLayerStyle(grpStyle);
    return contourGroup;
  }

  /**
   * Clean Native-FX 3D Extrusion (`<= 48` SO clones, ZERO `Black Outside`/`Subtract` stencil bloat).
   * Applies optional rounded Outside Stroke per slice + metallic Color/Gradient/Bevel shading!
   * Photoshop-Safe: automatically routes any `stickerSize`/`outerContourSize` into a separate behind-stack
   * `addStickerContour` group so Photoshop never sees `Group FrFX/OrGl` over `Outside Stroke` children.
   */
  function addShadedExtrusion(doc, masterSO, opts) {
    opts = opts || {};
    var linkId = opts.linkGroup || 1;
    var steps = _clamp(Math.round(opts.steps || 36), 4, 48);
    var startDx = opts.startDx || 0;
    var startDy = opts.startDy || 0;
    var totalDx = opts.dx !== undefined ? opts.dx : Math.round(doc.height * 0.015);
    var totalDy = opts.dy !== undefined ? opts.dy : Math.round(doc.height * 0.036);

    var strokeSize = opts.strokeSize !== undefined ? opts.strokeSize : (opts.outerRimRadius || 0);
    var strokeColor = opts.strokeColor || opts.outerRimColor || opts.topColor || "#991B1B";
    var strokePos = opts.strokePosition || "outside";
    var frontCol = opts.frontColor || opts.topColor || "#C81E1E";
    var backCol = opts.backColor || opts.bottomColor || "#450A0A";

    var stickerSize = opts.stickerSize !== undefined ? opts.stickerSize : (opts.outerContourSize || 0);
    var hasChildOutsideStroke = (strokeSize > 0 && opts.perSliceStroke === true && strokePos === "outside");
    var stickerGroup = null;
    if (stickerSize > 0) {
      stickerGroup = addStickerContour(doc, masterSO, {
        groupName: opts.stickerGroupName || "Sticker Outer Contour",
        linkGroup: linkId,
        startDx: startDx,
        startDy: startDy,
        dx: totalDx,
        dy: totalDy,
        steps: opts.stickerSteps || Math.min(steps, 24),
        innerStrokeSize: strokeSize > 0 ? strokeSize : 0,
        size: stickerSize,
        color: opts.stickerColor || opts.outerContourColor || "#FFFFFF",
        dropShadow: opts.dropShadow || opts.dropShadows || opts.shadows
      });
    }

    var extGroup = doc.addGroup(opts.groupName || "3D Extrusion");
    extGroup.blendMode = "normal";
    extGroup.colorLabel = opts.colorLabel || "blue";
    _toRootTop(doc, extGroup);

    for (var s = steps; s >= 1; s--) {
      var t = s / steps; // 1 = furthest back, 1/steps = closest to front
      var sliceCol = _lerpHex(frontCol, backCol, t);
      var sliceStyle = {
        colorOverlays: [{ enabled: true, color: sliceCol, opacity: 100, blendMode: "normal" }]
      };
      if (strokeSize > 0 && opts.perSliceStroke === true) {
        sliceStyle.strokes = [{
          enabled: true,
          size: strokeSize,
          position: strokePos,
          color: opts.perSliceStrokeGradient ? sliceCol : strokeColor,
          opacity: 100
        }];
      }
      addStyledPass(doc, masterSO, {
        name: "3D Step " + s,
        dx: startDx + totalDx * t,
        dy: startDy + totalDy * t,
        opacity: 100,
        linkGroup: linkId,
        parentGroup: extGroup,
        layerStyle: sliceStyle
      });
    }
    if ((hasChildOutsideStroke || (strokeSize > 0 && strokePos === "outside")) && opts.frontAnchor !== false) {
      var frontStyle = {
        colorOverlays: [{ enabled: true, color: frontCol, opacity: 100, blendMode: "normal" }]
      };
      if (hasChildOutsideStroke) {
        frontStyle.strokes = [{
          enabled: true,
          size: strokeSize,
          position: strokePos,
          color: opts.perSliceStrokeGradient ? frontCol : strokeColor,
          opacity: 100
        }];
      }
      addStyledPass(doc, masterSO, {
        name: "3D Front Contour Anchor",
        dx: startDx,
        dy: startDy,
        opacity: 100,
        linkGroup: linkId,
        parentGroup: extGroup,
        layerStyle: frontStyle
      });
    }

    var grpStyle = {};
    var hasGrpStyle = false;
    // Guard: NEVER attach Group Stroke when children carry Outside Stroke (Photoshop renders a solid bounding box).
    if (strokeSize > 0 && opts.perSliceStroke !== true && !hasChildOutsideStroke) {
      grpStyle.strokes = [{
        enabled: true,
        size: strokeSize,
        position: strokePos,
        color: strokeColor,
        opacity: 100
      }];
      hasGrpStyle = true;
    }
    if (opts.bevel) {
      grpStyle.bevels = Array.isArray(opts.bevel) ? opts.bevel : [opts.bevel];
      hasGrpStyle = true;
    }
    if (opts.gradientOverlay || (Array.isArray(opts.stops) && opts.stops.length >= 2)) {
      var gOpt = opts.gradientOverlay || {
        enabled: true,
        blendMode: opts.gradientBlendMode || "soft-light",
        opacity: opts.gradientOpacity !== undefined ? opts.gradientOpacity : 85,
        gradient: _makeGradientSpec(opts.stops, { angle: opts.angle !== undefined ? opts.angle : 115, scale: opts.scale || 1.15 })
      };
      grpStyle.gradientOverlays = [gOpt];
      hasGrpStyle = true;
    }
    if (!stickerGroup && (opts.dropShadow || opts.dropShadows || opts.shadows)) {
      var ds = opts.dropShadow || opts.dropShadows || opts.shadows;
      grpStyle.dropShadows = Array.isArray(ds) ? ds : [ds];
      hasGrpStyle = true;
    }
    if (hasGrpStyle) {
      extGroup.setLayerStyle(grpStyle);
    }

    return { extrusionGroup: extGroup, stickerGroup: stickerGroup, steps: steps };
  }

  /**
   * True Smooth 360-degree Outer Rim / Bevel Tray (`1` Smart Object with native `Outside Stroke` + optional `BevelEmboss`!).
   * Replaces 16-40 pixelated radial duplicate clones cleanly!
   */
  function addRadialRim360(doc, masterSO, opts) {
    opts = opts || {};
    var radius = opts.radius !== undefined ? opts.radius : 16;
    var rimGrad = null;
    if (Array.isArray(opts.stops) && opts.stops.length >= 2) {
      rimGrad = _makeGradientSpec(opts.stops, { angle: opts.angle !== undefined ? opts.angle : 125 });
    } else if (opts.gradient) {
      rimGrad = opts.gradient;
    }

    var strokeSpec = {
      enabled: true,
      size: radius,
      position: opts.position || "outside",
      color: opts.color || opts.topColor || "#FBBF24",
      opacity: opts.opacity !== undefined ? opts.opacity : 100,
      overprint: false
    };
    if (rimGrad) {
      strokeSpec.gradient = rimGrad;
    }

    var bevels = [];
    if (opts.bevel !== false) {
      if (opts.bevel && typeof opts.bevel === "object") {
        bevels.push(opts.bevel);
      } else {
        bevels.push({
          enabled: true,
          style: "inner-bevel",
          technique: "smooth",
          direction: "up",
          depth: opts.bevelDepth !== undefined ? opts.bevelDepth : 180,
          size: opts.bevelSize !== undefined ? opts.bevelSize : Math.max(3, Math.round(radius * 0.35)),
          soften: opts.bevelSoften || 0,
          angle: opts.lightAngle !== undefined ? opts.lightAngle : 120,
          altitude: 30,
          highlightMode: "screen",
          highlightColor: "#FFFFFF",
          highlightOpacity: opts.highlightOpacity !== undefined ? opts.highlightOpacity : 75,
          shadowMode: "multiply",
          shadowColor: opts.bottomColor || "#450A0A",
          shadowOpacity: opts.shadowOpacity !== undefined ? opts.shadowOpacity : 65,
          glossContour: opts.glossContour || "Linear"
        });
      }
    }

    var layerStyle = {
      strokes: [strokeSpec],
      bevels: bevels,
      blendInteriorElements: !!opts.blendInteriorElements
    };
    if (opts.fillColor) {
      layerStyle.colorOverlays = [{ enabled: true, color: opts.fillColor, opacity: 100 }];
    } else if (opts.fillGradient) {
      layerStyle.gradientOverlays = [{ enabled: true, opacity: 100, gradient: opts.fillGradient }];
    }
    if (opts.innerShadow) {
      layerStyle.innerShadows = Array.isArray(opts.innerShadow) ? opts.innerShadow : [opts.innerShadow];
    }
    if (opts.dropShadow) {
      layerStyle.dropShadows = Array.isArray(opts.dropShadow) ? opts.dropShadow : [opts.dropShadow];
    }

    return addStyledPass(doc, masterSO, {
      name: opts.groupName || opts.name || "Metallic Rim & Tray",
      dx: opts.shiftX || 0,
      dy: opts.shiftY || 0,
      fillOpacity: (opts.fillColor || opts.fillGradient || opts.keepFill) ? 100 : 0,
      colorLabel: opts.colorLabel || "blue",
      linkGroup: opts.linkGroup || 1,
      layerStyle: layerStyle
    });
  }

  /**
   * Native `fx` Saturated Hero Text Face (`1` SO layer: multi-stop GradientOverlay + BevelEmboss + InnerGlow + InnerShadow!).
   */
  function addTextFace(doc, masterSO, opts) {
    opts = opts || {};
    var stops = Array.isArray(opts.stops) && opts.stops.length >= 2
      ? opts.stops
      : [
          { position: 0, color: opts.topColor || "#FFB800" },
          { position: 0.55, color: opts.midColor || "#FF5A00" },
          { position: 1, color: opts.bottomColor || "#C81E00" }
        ];

    var style = {
      gradientOverlays: [{
        enabled: true,
        blendMode: "normal",
        opacity: 100,
        gradient: _makeGradientSpec(stops, {
          angle: opts.angle !== undefined ? opts.angle : 90,
          scale: opts.scale || 1.0,
          reverse: !!opts.reverse
        })
      }],
      bevels: opts.bevel ? (Array.isArray(opts.bevel) ? opts.bevel : [opts.bevel]) : [],
      innerGlows: opts.innerGlow ? (Array.isArray(opts.innerGlow) ? opts.innerGlow : [opts.innerGlow]) : [],
      innerShadows: opts.innerShadow ? (Array.isArray(opts.innerShadow) ? opts.innerShadow : [opts.innerShadow]) : [],
      strokes: opts.stroke ? (Array.isArray(opts.stroke) ? opts.stroke : [opts.stroke]) : [],
      colorOverlays: opts.colorOverlay ? [{ enabled: true, color: opts.colorOverlay, opacity: 100 }] : []
    };

    var face = addStyledPass(doc, masterSO, {
      name: opts.groupName || opts.name || "Hero Text Face",
      dx: opts.dx || 0,
      dy: opts.dy || 0,
      colorLabel: opts.colorLabel || "blue",
      linkGroup: opts.linkGroup || 1,
      layerStyle: style
    });

    return { faceGroup: face, faceLayer: face };
  }

  /**
   * Native Inner Bevel Shadow (`1` SO with `fillOpacity = 0` + `innerShadows`, replaces multi-SO subtract clones).
   */
  function addInnerBevelShadow(doc, masterSO, opts) {
    opts = opts || {};
    var dx = opts.dx !== undefined ? opts.dx : -6;
    var dy = opts.dy !== undefined ? opts.dy : -8;
    return addStyledPass(doc, masterSO, {
      name: opts.groupName || "Inner Bevel Depth",
      fillOpacity: 0,
      linkGroup: opts.linkGroup || 1,
      layerStyle: {
        innerShadows: [{
          enabled: true,
          blendMode: opts.blendMode || "multiply",
          color: opts.color || "#000000",
          opacity: opts.opacity !== undefined ? opts.opacity : 48,
          angle: _angleFromDxDy(dx, dy),
          distance: Math.hypot(dx, dy),
          choke: opts.choke || 0,
          size: opts.blur !== undefined ? opts.blur : 12
        }]
      }
    });
  }

  /**
   * Native Inner Bevel Highlight (`1` SO with `fillOpacity = 0` + sharp top-left `innerShadows` / `screen`).
   */
  function addInnerBevelHighlight(doc, masterSO, opts) {
    opts = opts || {};
    var dx = opts.dx !== undefined ? opts.dx : 5;
    var dy = opts.dy !== undefined ? opts.dy : 7;
    return addStyledPass(doc, masterSO, {
      name: opts.groupName || "Inner Bevel Highlight",
      fillOpacity: 0,
      linkGroup: opts.linkGroup || 1,
      layerStyle: {
        innerShadows: [{
          enabled: true,
          blendMode: opts.blendMode || "screen",
          color: opts.color || "#FFFFFF",
          opacity: opts.opacity !== undefined ? opts.opacity : 62,
          angle: _angleFromDxDy(dx, dy),
          distance: Math.hypot(dx, dy),
          choke: opts.choke || 15,
          size: opts.blur !== undefined ? opts.blur : 3
        }]
      }
    });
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
    rays.opacity = opts.opacity !== undefined ? opts.opacity : 18;
    // Note: any vector feathering on a 4K shape costs ~70s+ CPU; radial alphaStops already soften rays in <1s.
    var rayBlur = opts.blur !== undefined && opts.forceFeather ? opts.blur : 0;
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
    _intoGroup(doc, grp, sp);
    return grp;
  }

  /**
   * Standard top/bottom Presentation Labels group.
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

  /**
   * Two-Tier Stepped 3D Extrusion (`15pt + 3D` stacked over `(15pt + Expanded Stroke) + Deeper 3D`).
   * Builds Tier 2 (outer expanded silhouette extruded deeper with `perSliceStroke: true`) behind
   * Tier 1 (inner letter 3D depth) so stepped wooden/comic/badge 3D effects stay bold & chunky.
   */
  function addTieredExtrusion(doc, masterSO, opts) {
    opts = opts || {};
    var linkId = opts.linkGroup || 1;
    var t1 = opts.tier1 || opts.inner || {};
    var t2 = opts.tier2 || opts.outer || {};

    var baseDx = t2.dx !== undefined ? t2.dx : (opts.outerDx !== undefined ? opts.outerDx : 0);
    var baseDy = t2.dy !== undefined ? t2.dy : (opts.outerDy !== undefined ? opts.outerDy : Math.round(doc.height * 0.068));
    var innerDx = t1.dx !== undefined ? t1.dx : (opts.innerDx !== undefined ? opts.innerDx : Math.round(baseDx * 0.42));
    var innerDy = t1.dy !== undefined ? t1.dy : (opts.innerDy !== undefined ? opts.innerDy : Math.round(baseDy * 0.36));

    var outerStroke = t2.strokeSize !== undefined
      ? t2.strokeSize
      : (opts.outerStrokeSize !== undefined ? opts.outerStrokeSize : Math.max(12, Math.round(doc.height * 0.036)));
    var outerFront = t2.frontColor || opts.outerFrontColor || "#6B381B";
    var outerBack = t2.backColor || opts.outerBackColor || "#2A1207";

    var outerRes = addShadedExtrusion(doc, masterSO, {
      groupName: t2.groupName || opts.outerGroupName || "Tier 2 - Expanded 3D Base",
      linkGroup: linkId,
      steps: _clamp(Math.round(t2.steps || 26), 6, 36),
      startDx: t2.startDx || 0,
      startDy: t2.startDy || 0,
      dx: baseDx,
      dy: baseDy,
      strokeSize: outerStroke,
      strokeColor: t2.strokeColor || outerFront,
      perSliceStroke: true,
      perSliceStrokeGradient: t2.perSliceStrokeGradient !== false,
      frontColor: outerFront,
      backColor: outerBack,
      bevel: t2.bevel || opts.outerBevel,
      gradientOverlay: t2.gradientOverlay,
      stops: t2.stops,
      angle: t2.angle,
      stickerSize: t2.stickerSize !== undefined ? t2.stickerSize : (opts.stickerSize || 0),
      stickerColor: t2.stickerColor || opts.stickerColor,
      dropShadow: t2.dropShadow || t2.dropShadows || t2.shadows || opts.dropShadow || opts.dropShadows || opts.shadows
    });

    var innerRes = null;
    if (opts.includeInner !== false && (Math.abs(innerDx) >= 1 || Math.abs(innerDy) >= 1)) {
      var innerFront = t1.frontColor || opts.innerFrontColor || "#B97D4B";
      var innerBack = t1.backColor || opts.innerBackColor || "#7C4823";
      innerRes = addShadedExtrusion(doc, masterSO, {
        groupName: t1.groupName || opts.innerGroupName || "Tier 1 - Inner 3D Depth",
        linkGroup: linkId,
        steps: _clamp(Math.round(t1.steps || 14), 4, 24),
        startDx: t1.startDx || 0,
        startDy: t1.startDy || 0,
        dx: innerDx,
        dy: innerDy,
        strokeSize: t1.strokeSize || 0,
        perSliceStroke: !!(t1.strokeSize > 0),
        perSliceStrokeGradient: true,
        frontColor: innerFront,
        backColor: innerBack,
        bevel: t1.bevel,
        gradientOverlay: t1.gradientOverlay,
        stops: t1.stops,
        angle: t1.angle
      });
    }

    return { outer: outerRes, inner: innerRes };
  }

  /**
   * 100% Live-Editable Surface Grain / Striation Overlay strictly bounded to `masterSO` alpha.
   * Presets: "wood" | "brushed" | "stone" (or pass custom `stops`).
   */
  function addFaceTexturePass(doc, masterSO, opts) {
    opts = opts || {};
    var preset = opts.preset || "wood";
    var cA = opts.colorA || (preset === "brushed" ? "#E2E8F0" : (preset === "stone" ? "#64748B" : "#E8BE91"));
    var cB = opts.colorB || (preset === "brushed" ? "#475569" : (preset === "stone" ? "#1E293B" : "#9E6334"));
    var stops = Array.isArray(opts.stops) && opts.stops.length >= 2 ? opts.stops : [
      { position: 0.00, color: cA },
      { position: 0.09, color: cB },
      { position: 0.17, color: cA },
      { position: 0.24, color: _lerpHex(cA, cB, 0.72) },
      { position: 0.34, color: cA },
      { position: 0.43, color: cB },
      { position: 0.52, color: _lerpHex(cA, cB, 0.35) },
      { position: 0.61, color: cB },
      { position: 0.71, color: cA },
      { position: 0.80, color: _lerpHex(cA, cB, 0.82) },
      { position: 0.90, color: cA },
      { position: 1.00, color: cB }
    ];
    var defaultAngle = preset === "wood" ? 4 : (preset === "brushed" ? 0 : 32);

    var style = {
      gradientOverlays: [{
        enabled: true,
        blendMode: "normal",
        opacity: 100,
        gradient: _makeGradientSpec(stops, {
          angle: opts.angle !== undefined ? opts.angle : defaultAngle,
          scale: opts.scale !== undefined ? opts.scale : (preset === "wood" ? 0.42 : 0.30)
        })
      }]
    };
    if (opts.satin) {
      style.satins = Array.isArray(opts.satin) ? opts.satin : [opts.satin];
    }

    return addStyledPass(doc, masterSO, {
      name: opts.name || "Surface Material Grain",
      dx: opts.dx || 0,
      dy: opts.dy || 0,
      fillOpacity: 100,
      opacity: opts.opacity !== undefined ? opts.opacity : 34,
      blendMode: opts.blendMode || "soft-light",
      linkGroup: opts.linkGroup || 1,
      layerStyle: style
    });
  }

  return {
    createSourceSO: createSourceSO,
    placeMasterSO: placeMasterSO,
    keepMasterOnTop: keepMasterOnTop,
    addStyledPass: addStyledPass,
    addStudioBackdrop: addStudioBackdrop,
    addLightRays: addLightRays,
    addSparkle: addSparkle,
    addDropShadow: addDropShadow,
    addStickerContour: addStickerContour,
    addShadedExtrusion: addShadedExtrusion,
    addTieredExtrusion: addTieredExtrusion,
    addRadialRim360: addRadialRim360,
    addTextFace: addTextFace,
    addFaceTexturePass: addFaceTexturePass,
    addInnerBevelShadow: addInnerBevelShadow,
    addInnerBevelHighlight: addInnerBevelHighlight,
    addPresentationLabels: addPresentationLabels
  };
})();
