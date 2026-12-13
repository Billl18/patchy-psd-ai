#include "ui/script_vector.hpp"
#include "ui/script_api.hpp"
#include "core/contour_presets.hpp"
#include "core/layer_render_utils.hpp"
#include "ui/custom_shape_library.hpp"
#include "ui/gradient_library.hpp"
#include "ui/main_window_shared.hpp"
#include "ui/pattern_library.hpp"
#include "ui/qt_geometry.hpp"
#include "ui/shape_appearance_dialog.hpp"
#include <QColor>
#include <algorithm>
#include <cmath>

namespace patchy::ui::script_vector {
namespace {
RgbColor color(const QString& text) {
  const QColor c(text);
  // Solid vector paints use the native RGB model; opacity is a layer/stroke property.
  if (!c.isValid() || c.alpha() != 255) { invalid("color"); }
  return {static_cast<std::uint8_t>(c.red()), static_cast<std::uint8_t>(c.green()), static_cast<std::uint8_t>(c.blue())};
}
QString color_json(RgbColor c) { return QColor(c.red, c.green, c.blue).name(); }
int choice(const QJsonObject& obj, const QString& key, const QStringList& values, int fallback) {
  if (!obj.contains(key)) { return fallback; }
  const int i = static_cast<int>(values.indexOf(string(obj, key)));
  if (i < 0) { invalid(key); }
  return i;
}
const QStringList gradient_types{"linear", "radial", "angle", "reflected", "diamond"};
const QStringList interpolations{"classic", "perceptual", "linear", "smooth", "stripes"};
QJsonObject gradient_json(const LayerStyleGradient& g) {
  QJsonArray colors, alpha, minimum, maximum;
  for (const auto& s : g.color_stops) { colors.append(QJsonObject{{"position", s.location}, {"color", color_json(s.color)}, {"midpoint", s.midpoint},
      {"kind", s.kind == GradientColorStop::Kind::Foreground ? "foreground" : s.kind == GradientColorStop::Kind::Background ? "background" : "color"}}); }
  for (const auto& s : g.alpha_stops) { alpha.append(QJsonObject{{"position", s.location}, {"opacity", s.opacity}, {"midpoint", s.midpoint}}); }
  for (auto v : g.noise.minimum) { minimum.append(v); }
  for (auto v : g.noise.maximum) { maximum.append(v); }
  return {{"form", g.form == GradientDefinitionForm::Noise ? "noise" : "solid"}, {"name", QString::fromStdString(g.name)},
    {"type", gradient_types.value(static_cast<int>(g.type), "linear")}, {"colorStops", colors}, {"alphaStops", alpha},
    {"smoothness", g.smoothness}, {"angle", g.angle_degrees}, {"scale", g.scale}, {"reverse", g.reverse},
    {"dither", g.dither}, {"interpolation", interpolations.value(static_cast<int>(g.interpolation))},
    {"alignWithLayer", g.align_with_layer}, {"offsetX", g.offset_x_percent}, {"offsetY", g.offset_y_percent},
    {"noise", QJsonObject{{"seed", static_cast<double>(g.noise.seed)}, {"roughness", g.noise.roughness},
      {"transparency", g.noise.add_transparency}, {"restrictColors", g.noise.restrict_colors},
      {"colorModel", QStringList{"rgb", "hsb", "lab"}.value(static_cast<int>(g.noise.color_model))},
      {"minimum", minimum}, {"maximum", maximum}}}};
}
LayerStyleGradient gradient(ScriptEngineHost& host, const QJsonObject& v, LayerStyleGradient g) {
  keys(v, {"presetId", "foreground", "background", "form", "name", "type", "colorStops", "alphaStops", "smoothness",
           "angle", "scale", "reverse", "dither", "interpolation", "alignWithLayer", "offsetX", "offsetY", "noise"});
  if (v.contains("presetId")) {
    if (v.contains("colorStops") || v.contains("alphaStops") || v.contains("noise") || v.contains("form")) { invalid("gradient.presetId"); }
    const auto* preset = host.vector_gradient_library().find_entry(string(v, "presetId"));
    if (!preset) { invalid("gradient.presetId"); }
    static_cast<GradientDefinition&>(g) = preset->definition;
  }
  g.form = static_cast<GradientDefinitionForm>(choice(v, "form", {"solid", "noise"}, static_cast<int>(g.form)));
  g.name = string(v, "name", QString::fromStdString(g.name)).toStdString();
  g.type = static_cast<LayerStyleGradientType>(choice(v, "type", gradient_types, static_cast<int>(g.type)));
  g.smoothness = static_cast<std::uint16_t>(integer(v, "smoothness", g.smoothness, 0, 4096));
  g.angle_degrees = static_cast<float>(number(v, "angle", g.angle_degrees, -36000, 36000));
  g.scale = static_cast<float>(number(v, "scale", g.scale, 0.0001, 10000));
  g.reverse = boolean(v, "reverse", g.reverse); g.dither = boolean(v, "dither", g.dither);
  g.interpolation = static_cast<GradientInterpolationMethod>(choice(v, "interpolation", interpolations, static_cast<int>(g.interpolation)));
  g.align_with_layer = boolean(v, "alignWithLayer", g.align_with_layer);
  g.offset_x_percent = static_cast<float>(number(v, "offsetX", g.offset_x_percent));
  g.offset_y_percent = static_cast<float>(number(v, "offsetY", g.offset_y_percent));
  if (v.contains("colorStops")) {
    if (!v["colorStops"].isArray() || v["colorStops"].toArray().size() > 256) { invalid("colorStops"); }
    g.color_stops.clear();
    for (const auto& stop : v["colorStops"].toArray()) {
      if (!stop.isObject()) { invalid("colorStops"); }
      const auto s = stop.toObject(); keys(s, {"position", "color", "midpoint", "kind"});
      GradientColorStop parsed;
      parsed.location = static_cast<float>(required_number(s, "position", 0, 1));
      parsed.midpoint = static_cast<float>(number(s, "midpoint", 0.5, 0, 1));
      parsed.kind = static_cast<GradientColorStop::Kind>(choice(s, "kind", {"color", "foreground", "background"}, 0));
      parsed.color = color(string(s, "color", "#000000"));
      g.color_stops.push_back(parsed);
    }
    std::stable_sort(g.color_stops.begin(), g.color_stops.end(), [](const auto& a, const auto& b) { return a.location < b.location; });
  }
  if (v.contains("alphaStops")) {
    if (!v["alphaStops"].isArray() || v["alphaStops"].toArray().size() > 256) { invalid("alphaStops"); }
    g.alpha_stops.clear();
    for (const auto& stop : v["alphaStops"].toArray()) {
      if (!stop.isObject()) { invalid("alphaStops"); }
      const auto s = stop.toObject(); keys(s, {"position", "opacity", "midpoint"});
      g.alpha_stops.push_back({static_cast<float>(required_number(s, "position", 0, 1)),
        static_cast<float>(required_number(s, "opacity", 0, 1)), static_cast<float>(number(s, "midpoint", 0.5, 0, 1))});
    }
    std::stable_sort(g.alpha_stops.begin(), g.alpha_stops.end(), [](const auto& a, const auto& b) { return a.location < b.location; });
  }
  if (v.contains("noise")) {
    const auto n = child_object(v, "noise");
    keys(n, {"seed", "roughness", "transparency", "restrictColors", "colorModel", "minimum", "maximum"});
    const auto seed = number(n, "seed", g.noise.seed, 0, 4294967295.0);
    if (std::floor(seed) != seed) { invalid("noise.seed"); }
    g.noise.seed = static_cast<std::uint32_t>(seed);
    g.noise.roughness = static_cast<std::uint16_t>(integer(n, "roughness", g.noise.roughness, 0, 4096));
    g.noise.add_transparency = boolean(n, "transparency", g.noise.add_transparency);
    g.noise.restrict_colors = boolean(n, "restrictColors", g.noise.restrict_colors);
    g.noise.color_model = static_cast<GradientNoiseColorModel>(choice(n, "colorModel", {"rgb", "hsb", "lab"}, static_cast<int>(g.noise.color_model)));
    for (const auto& key : {QStringLiteral("minimum"), QStringLiteral("maximum")}) {
      if (!n.contains(key)) { continue; }
      if (!n[key].isArray() || n[key].toArray().size() != 4) { invalid(key); }
      auto& destination = key == "minimum" ? g.noise.minimum : g.noise.maximum;
      const auto array = n[key].toArray();
      for (int i = 0; i < 4; ++i) { destination[static_cast<std::size_t>(i)] = static_cast<std::uint16_t>(integer({{"v", array[i]}}, "v", 0, 0, 100)); }
    }
    for (std::size_t i = 0; i < 4; ++i) { if (g.noise.minimum[i] > g.noise.maximum[i]) { invalid("noise.minimum"); } }
  }
  if (g.form == GradientDefinitionForm::Solid && g.color_stops.empty()) {
    if (v.contains("colorStops")) { invalid("colorStops.length"); }
    g.color_stops = {{0, {0, 0, 0}}, {1, {255, 255, 255}}};
  }
  const auto fg = color(string(v, "foreground", "#000000")), bg = color(string(v, "background", "#ffffff"));
  if (v.contains("presetId") || v.contains("colorStops") || v.contains("foreground") || v.contains("background")) {
    static_cast<GradientDefinition&>(g) = resolve_gradient_definition(g, fg, bg);
  }
  return g;
}
}
VectorFill paint(ScriptEngineHost& host, const QJsonValue& input, PatternStore& patterns, VectorFill result) {
  QJsonObject v;
  if (input.isString()) {
    v = {{"type", input.toString() == "none" ? "none" : "solid"}};
    if (input.toString() != "none") { v["color"] = input.toString(); }
  }
  else if (input.isObject()) { v = input.toObject(); }
  else { invalid("paint"); }
  const auto kind = string(v, "type", paint_json(result)["type"].toString());
  if (kind == "none") { keys(v, {"type"}); result.kind = VectorFillKind::None; }
  else if (kind == "solid") { keys(v, {"type", "color"}); result.kind = VectorFillKind::Solid; result.color = color(string(v, "color", color_json(result.color))); }
  else if (kind == "gradient") {
    keys(v, {"type", "gradient"});
    result.kind = VectorFillKind::Gradient;
    result.gradient = gradient(host, v.contains("gradient") ? child_object(v, "gradient") : QJsonObject{}, result.gradient);
  } else if (kind == "pattern") {
    keys(v, {"type", "source", "resourceId", "scale", "angle", "linked", "offsetX", "offsetY"});
    result.kind = VectorFillKind::Pattern;
    if (v.contains("resourceId") || v.contains("source")) {
      const auto source = string(v, "source", "document"), id = string(v, "resourceId");
      std::optional<PatternResource> resource;
      if (source == "library") { resource = host.vector_pattern_library().resource_for_entry(id); }
      else if (source == "document") {
        if (const auto* found = patterns.find(id.toStdString())) { resource = *found; }
      } else { invalid("pattern.source"); }
      if (!resource || pattern_tile_is_unrenderable(resource->tile)) { invalid("pattern.resourceId"); }
      if (source == "library") {
        if (const auto* old = patterns.find(resource->id); old && !presets::pattern_tiles_equal(old->tile, resource->tile)) {
          const auto same = std::find_if(patterns.patterns.begin(), patterns.patterns.end(), [&](const auto& p) {
            return p.name == resource->name && presets::pattern_tiles_equal(p.tile, resource->tile);
          });
          if (same != patterns.patterns.end()) { resource->id = same->id; }
          else { do { resource->id = generate_pattern_uuid(); } while (patterns.find(resource->id)); }
        }
        resource->provenance = PatternProvenance::Authored;
        patterns.adopt(*resource);
      }
      result.pattern_id = resource->id; result.pattern_name = resource->name;
    }
    if (!patterns.find(result.pattern_id)) { invalid("pattern.resourceId"); }
    result.pattern_scale = number(v, "scale", result.pattern_scale, 0.0001, 10000);
    result.pattern_angle_degrees = number(v, "angle", result.pattern_angle_degrees, -36000, 36000);
    result.pattern_linked = boolean(v, "linked", result.pattern_linked);
    result.pattern_phase_x = number(v, "offsetX", result.pattern_phase_x);
    result.pattern_phase_y = number(v, "offsetY", result.pattern_phase_y);
  } else { invalid("paint.type"); }
  return result;
}
QJsonObject paint_json(const VectorFill& p) {
  switch (p.kind) {
    case VectorFillKind::None: return {{"type", "none"}};
    case VectorFillKind::Solid: return {{"type", "solid"}, {"color", color_json(p.color)}};
    case VectorFillKind::Gradient: return {{"type", "gradient"}, {"gradient", gradient_json(p.gradient)}};
    case VectorFillKind::Pattern: return {{"type", "pattern"}, {"source", "document"}, {"resourceId", QString::fromStdString(p.pattern_id)},
      {"scale", p.pattern_scale}, {"angle", p.pattern_angle_degrees}, {"linked", p.pattern_linked}, {"offsetX", p.pattern_phase_x}, {"offsetY", p.pattern_phase_y}};
  }
  return {};
}
VectorStroke stroke(ScriptEngineHost& host, const QJsonObject& v, PatternStore& patterns, VectorStroke s) {
  keys(v, {"enabled", "fillEnabled", "width", "paint", "alignment", "cap", "join", "dashes", "dashOffset", "miterLimit", "opacity", "blendMode", "scaleLock", "adjust"});
  s.enabled = boolean(v, "enabled", s.enabled); s.fill_enabled = boolean(v, "fillEnabled", s.fill_enabled);
  s.width = number(v, "width", s.width, 0, 30000);
  if (v.contains("paint")) { s.content = paint(host, v["paint"], patterns, s.content); }
  s.alignment = static_cast<VectorStrokeAlignment>(choice(v, "alignment", {"inside", "center", "outside"}, static_cast<int>(s.alignment)));
  s.cap = static_cast<VectorStrokeCap>(choice(v, "cap", {"butt", "round", "square"}, static_cast<int>(s.cap)));
  s.join = static_cast<VectorStrokeJoin>(choice(v, "join", {"miter", "round", "bevel"}, static_cast<int>(s.join)));
  s.dash_offset = number(v, "dashOffset", s.dash_offset);
  s.miter_limit = number(v, "miterLimit", s.miter_limit, 1, 10000);
  s.opacity = number(v, "opacity", s.opacity, 0, 1);
  s.scale_lock = boolean(v, "scaleLock", s.scale_lock); s.stroke_adjust = boolean(v, "adjust", s.stroke_adjust);
  if (v.contains("blendMode") && !script_blend_mode_from_id(string(v, "blendMode"), &s.blend_mode)) { invalid("stroke.blendMode"); }
  if (s.blend_mode == BlendMode::PassThrough) { invalid("stroke.blendMode"); }
  if (v.contains("dashes")) {
    if (!v["dashes"].isArray() || v["dashes"].toArray().size() > 64) { invalid("dashes"); }
    s.dashes.clear();
    for (const auto& d : v["dashes"].toArray()) { s.dashes.push_back(required_number({{"dash", d}}, "dash", 0, 10000)); }
    // A 0 entry is a dot (Round or Square caps); the pattern still needs a length.
    if (!s.dashes.empty() && std::none_of(s.dashes.begin(), s.dashes.end(), [](double d) { return d > 0.0; })) { invalid("dashes"); }
  }
  return s;
}
QJsonObject stroke_json(const VectorStroke& s) {
  QJsonArray dashes;
  for (auto d : s.dashes) { dashes.append(d); }
  return {{"enabled", s.enabled}, {"fillEnabled", s.fill_enabled}, {"width", s.width}, {"paint", paint_json(s.content)},
    {"alignment", QStringList{"inside", "center", "outside"}.value(static_cast<int>(s.alignment))},
    {"cap", QStringList{"butt", "round", "square"}.value(static_cast<int>(s.cap))},
    {"join", QStringList{"miter", "round", "bevel"}.value(static_cast<int>(s.join))},
    {"dashes", dashes}, {"dashOffset", s.dash_offset}, {"miterLimit", s.miter_limit}, {"opacity", s.opacity},
    {"blendMode", script_blend_mode_id(s.blend_mode)}, {"scaleLock", s.scale_lock}, {"adjust", s.stroke_adjust}};
}
QJsonObject resources(ScriptEngineHost& host, const Document& doc) {
  QJsonArray shapes, gradients, patterns;
  for (const auto& s : host.vector_custom_shape_library().entries()) {
    shapes.append(QJsonObject{{"resourceId", s.id}, {"name", s.name}, {"folder", s.folder}});
  }
  for (const auto& g : host.vector_gradient_library().entries()) {
    gradients.append(QJsonObject{{"presetId", g.storage_id}, {"name", g.name}, {"folder", g.folder}});
  }
  for (const auto& p : host.vector_pattern_library().entries()) {
    patterns.append(QJsonObject{{"source", "library"}, {"resourceId", p.storage_id}, {"name", p.name},
      {"folder", p.folder}, {"width", p.size.width()}, {"height", p.size.height()}});
  }
  for (const auto& p : doc.metadata().patterns.patterns) {
    patterns.append(QJsonObject{{"source", "document"}, {"resourceId", QString::fromStdString(p.id)},
      {"name", QString::fromStdString(p.name)}, {"width", p.tile.width()}, {"height", p.tile.height()}});
  }
  return {{"customShapes", shapes}, {"gradients", gradients}, {"patterns", patterns}};
}
}  // namespace patchy::ui::script_vector

namespace patchy::ui {
namespace {

using namespace script_vector;

RgbColor parse_style_color(const QString& text) {
  const QColor c(text);
  if (!c.isValid() || c.alpha() != 255) { invalid("color"); }
  return {static_cast<std::uint8_t>(c.red()), static_cast<std::uint8_t>(c.green()), static_cast<std::uint8_t>(c.blue())};
}

QString style_color_json(RgbColor c) { return QColor(c.red, c.green, c.blue).name(); }

BlendMode parse_effect_blend_mode(const QJsonObject& obj, const QString& key, BlendMode fallback) {
  if (!obj.contains(key)) { return fallback; }
  BlendMode mode{};
  if (!script_blend_mode_from_id(string(obj, key), &mode) || mode == BlendMode::PassThrough) { invalid(key); }
  return mode;
}

float pct_to_unit(const QJsonObject& obj, const QString& key, float fallback_unit, double min_pct = 0.0, double max_pct = 100.0) {
  return static_cast<float>(number(obj, key, static_cast<double>(fallback_unit) * 100.0, min_pct, max_pct) / 100.0);
}

StyleContour parse_style_contour(const QJsonValue& val) {
  if (val.isUndefined() || val.isNull()) { return {}; }
  if (val.isString()) {
    const QString name = val.toString().trimmed();
    if (const auto* preset = find_builtin_contour_preset(name.toStdString())) { return preset->contour; }
    for (const auto& preset : builtin_contour_presets()) {
      if (name.compare(QString::fromUtf8(preset.english_name), Qt::CaseInsensitive) == 0 ||
          name.compare(QString::fromUtf8(preset.id), Qt::CaseInsensitive) == 0) {
        return preset.contour;
      }
    }
    invalid("contour");
  }
  if (!val.isObject()) { invalid("contour"); }
  const auto obj = val.toObject();
  keys(obj, {"name", "points"});
  StyleContour c;
  c.name = string(obj, "name", QStringLiteral("Linear")).toStdString();
  if (obj.contains("points")) {
    if (!obj["points"].isArray() || obj["points"].toArray().size() > 64) { invalid("contour.points"); }
    for (const auto& entry : obj["points"].toArray()) {
      if (!entry.isObject()) { invalid("contour.points"); }
      const auto p = entry.toObject();
      keys(p, {"x", "y", "corner"});
      c.points.push_back({static_cast<float>(required_number(p, "x", 0, 255)),
                          static_cast<float>(required_number(p, "y", 0, 255)),
                          boolean(p, "corner", false)});
    }
  }
  return c;
}

QJsonObject style_contour_json(const StyleContour& c) {
  QJsonArray pts;
  for (const auto& p : c.points) { pts.append(QJsonObject{{"x", p.x}, {"y", p.y}, {"corner", p.corner}}); }
  return {{"name", QString::fromStdString(c.name)}, {"points", pts}};
}

int style_choice(const QJsonObject& obj, const QString& key, const QStringList& values, int fallback) {
  if (!obj.contains(key)) { return fallback; }
  const int i = static_cast<int>(values.indexOf(string(obj, key)));
  if (i < 0) { invalid(key); }
  return i;
}

LayerStyleGradient parse_style_gradient(ScriptEngineHost& host, const QJsonValue& val) {
  if (!val.isObject()) { invalid("gradient"); }
  const auto v = val.toObject();
  keys(v, {"presetId", "foreground", "background", "form", "name", "type", "colorStops", "alphaStops", "smoothness",
           "angle", "scale", "reverse", "dither", "interpolation", "alignWithLayer", "offsetX", "offsetY", "noise"});
  LayerStyleGradient g;
  if (v.contains("presetId")) {
    if (v.contains("colorStops") || v.contains("alphaStops") || v.contains("noise") || v.contains("form")) { invalid("gradient.presetId"); }
    const auto* preset = host.vector_gradient_library().find_entry(string(v, "presetId"));
    if (!preset) { invalid("gradient.presetId"); }
    static_cast<GradientDefinition&>(g) = preset->definition;
  }
  const QStringList gtypes{"linear", "radial", "angle", "reflected", "diamond", "shapeburst"};
  const QStringList interps{"classic", "perceptual", "linear", "smooth", "stripes"};
  g.form = static_cast<GradientDefinitionForm>(style_choice(v, "form", {"solid", "noise"}, static_cast<int>(g.form)));
  g.name = string(v, "name", QStringLiteral("Custom")).toStdString();
  g.type = static_cast<LayerStyleGradientType>(style_choice(v, "type", gtypes, static_cast<int>(g.type)));
  g.smoothness = static_cast<std::uint16_t>(integer(v, "smoothness", g.smoothness, 0, 4096));
  g.angle_degrees = static_cast<float>(number(v, "angle", g.angle_degrees, -36000, 36000));
  g.scale = static_cast<float>(number(v, "scale", g.scale, 0.01, 150.0));
  g.reverse = boolean(v, "reverse", g.reverse);
  g.dither = boolean(v, "dither", g.dither);
  g.interpolation = static_cast<GradientInterpolationMethod>(style_choice(v, "interpolation", interps, static_cast<int>(g.interpolation)));
  g.align_with_layer = boolean(v, "alignWithLayer", g.align_with_layer);
  g.offset_x_percent = static_cast<float>(number(v, "offsetX", g.offset_x_percent, -1000, 1000));
  g.offset_y_percent = static_cast<float>(number(v, "offsetY", g.offset_y_percent, -1000, 1000));
  if (v.contains("colorStops")) {
    if (!v["colorStops"].isArray() || v["colorStops"].toArray().size() > 256) { invalid("colorStops"); }
    g.color_stops.clear();
    for (const auto& stop : v["colorStops"].toArray()) {
      if (!stop.isObject()) { invalid("colorStops"); }
      const auto s = stop.toObject();
      keys(s, {"position", "color", "midpoint", "kind"});
      GradientColorStop parsed;
      parsed.location = static_cast<float>(required_number(s, "position", 0, 1));
      parsed.midpoint = static_cast<float>(number(s, "midpoint", 0.5, 0, 1));
      parsed.kind = static_cast<GradientColorStop::Kind>(style_choice(s, "kind", {"color", "foreground", "background"}, 0));
      parsed.color = parse_style_color(string(s, "color", "#000000"));
      g.color_stops.push_back(parsed);
    }
    std::stable_sort(g.color_stops.begin(), g.color_stops.end(), [](const auto& a, const auto& b) { return a.location < b.location; });
  }
  if (v.contains("alphaStops")) {
    if (!v["alphaStops"].isArray() || v["alphaStops"].toArray().size() > 256) { invalid("alphaStops"); }
    g.alpha_stops.clear();
    for (const auto& stop : v["alphaStops"].toArray()) {
      if (!stop.isObject()) { invalid("alphaStops"); }
      const auto s = stop.toObject();
      keys(s, {"position", "opacity", "midpoint"});
      g.alpha_stops.push_back({static_cast<float>(required_number(s, "position", 0, 1)),
                               static_cast<float>(required_number(s, "opacity", 0, 1)),
                               static_cast<float>(number(s, "midpoint", 0.5, 0, 1))});
    }
    std::stable_sort(g.alpha_stops.begin(), g.alpha_stops.end(), [](const auto& a, const auto& b) { return a.location < b.location; });
  }
  if (g.form == GradientDefinitionForm::Solid && g.color_stops.empty()) {
    g.color_stops = {{0, {0, 0, 0}}, {1, {255, 255, 255}}};
  }
  const auto fg = parse_style_color(string(v, "foreground", "#000000"));
  const auto bg = parse_style_color(string(v, "background", "#ffffff"));
  static_cast<GradientDefinition&>(g) = resolve_gradient_definition(g, fg, bg);
  return g;
}

QJsonObject style_gradient_json(const LayerStyleGradient& g) {
  QJsonArray colors, alpha;
  for (const auto& s : g.color_stops) {
    colors.append(QJsonObject{{"position", s.location}, {"color", style_color_json(s.color)}, {"midpoint", s.midpoint},
                              {"kind", s.kind == GradientColorStop::Kind::Foreground ? "foreground" : s.kind == GradientColorStop::Kind::Background ? "background" : "color"}});
  }
  for (const auto& s : g.alpha_stops) {
    alpha.append(QJsonObject{{"position", s.location}, {"opacity", s.opacity}, {"midpoint", s.midpoint}});
  }
  return {{"form", g.form == GradientDefinitionForm::Noise ? "noise" : "solid"},
          {"name", QString::fromStdString(g.name)},
          {"type", QStringList{"linear", "radial", "angle", "reflected", "diamond", "shapeburst"}.value(static_cast<int>(g.type), "linear")},
          {"colorStops", colors}, {"alphaStops", alpha}, {"smoothness", g.smoothness},
          {"angle", g.angle_degrees}, {"scale", g.scale}, {"reverse", g.reverse}, {"dither", g.dither},
          {"interpolation", QStringList{"classic", "perceptual", "linear", "smooth", "stripes"}.value(static_cast<int>(g.interpolation), "classic")},
          {"alignWithLayer", g.align_with_layer}, {"offsetX", g.offset_x_percent}, {"offsetY", g.offset_y_percent}};
}

template<class T, class Fn>
void parse_effect_list(const QJsonObject& root, const QString& key, std::vector<T>& dst, Fn&& parse_item) {
  if (!root.contains(key)) { return; }
  if (!root[key].isArray() || root[key].toArray().size() > 16) { invalid(key); }
  for (const auto& entry : root[key].toArray()) {
    if (!entry.isObject()) { invalid(key); }
    dst.push_back(parse_item(entry.toObject()));
  }
}

LayerDropShadow parse_drop_shadow(const QJsonObject& v) {
  keys(v, {"enabled", "blendMode", "color", "opacity", "angle", "distance", "spread", "size",
           "layerConceals", "useGlobalLight", "continuous", "fade", "contour", "antiAliased", "noise"});
  LayerDropShadow s;
  s.enabled = boolean(v, "enabled", true);
  s.blend_mode = parse_effect_blend_mode(v, "blendMode", s.blend_mode);
  if (v.contains("color")) { s.color = parse_style_color(string(v, "color")); }
  s.opacity = pct_to_unit(v, "opacity", s.opacity);
  s.angle_degrees = static_cast<float>(number(v, "angle", s.angle_degrees, -360, 360));
  s.distance = static_cast<float>(number(v, "distance", s.distance, 0, 30000));
  s.spread = pct_to_unit(v, "spread", s.spread);
  s.size = static_cast<float>(number(v, "size", s.size, 0, 2000));
  s.layer_conceals = boolean(v, "layerConceals", s.layer_conceals);
  s.use_global_light = boolean(v, "useGlobalLight", s.use_global_light);
  s.continuous = boolean(v, "continuous", s.continuous);
  s.fade = pct_to_unit(v, "fade", s.fade);
  if (v.contains("contour")) { s.contour = parse_style_contour(v["contour"]); }
  s.anti_aliased = boolean(v, "antiAliased", s.anti_aliased);
  s.noise = static_cast<float>(number(v, "noise", s.noise, 0, 100));
  return s;
}

LayerInnerShadow parse_inner_shadow(const QJsonObject& v) {
  keys(v, {"enabled", "blendMode", "color", "opacity", "angle", "distance", "choke", "size",
           "useGlobalLight", "contour", "antiAliased", "noise"});
  LayerInnerShadow s;
  s.enabled = boolean(v, "enabled", true);
  s.blend_mode = parse_effect_blend_mode(v, "blendMode", s.blend_mode);
  if (v.contains("color")) { s.color = parse_style_color(string(v, "color")); }
  s.opacity = pct_to_unit(v, "opacity", s.opacity);
  s.angle_degrees = static_cast<float>(number(v, "angle", s.angle_degrees, -360, 360));
  s.distance = static_cast<float>(number(v, "distance", s.distance, 0, 30000));
  s.choke = pct_to_unit(v, "choke", s.choke);
  s.size = static_cast<float>(number(v, "size", s.size, 0, 2000));
  s.use_global_light = boolean(v, "useGlobalLight", s.use_global_light);
  if (v.contains("contour")) { s.contour = parse_style_contour(v["contour"]); }
  s.anti_aliased = boolean(v, "antiAliased", s.anti_aliased);
  s.noise = static_cast<float>(number(v, "noise", s.noise, 0, 100));
  return s;
}

LayerOuterGlow parse_outer_glow(ScriptEngineHost& host, const QJsonObject& v) {
  keys(v, {"enabled", "blendMode", "color", "opacity", "spread", "size", "technique", "range",
           "contour", "antiAliased", "jitter", "noise", "gradient"});
  LayerOuterGlow g;
  g.enabled = boolean(v, "enabled", true);
  g.blend_mode = parse_effect_blend_mode(v, "blendMode", BlendMode::Screen);
  if (v.contains("color")) { g.color = parse_style_color(string(v, "color")); }
  g.opacity = pct_to_unit(v, "opacity", g.opacity);
  g.spread = pct_to_unit(v, "spread", g.spread);
  g.size = static_cast<float>(number(v, "size", g.size, 0, 2000));
  g.technique = static_cast<LayerGlowTechnique>(style_choice(v, "technique", {"softer", "precise"}, static_cast<int>(g.technique)));
  g.range = static_cast<float>(number(v, "range", g.range, 1, 100));
  if (v.contains("contour")) { g.contour = parse_style_contour(v["contour"]); }
  g.anti_aliased = boolean(v, "antiAliased", g.anti_aliased);
  g.jitter = static_cast<float>(number(v, "jitter", g.jitter, 0, 100));
  g.noise = static_cast<float>(number(v, "noise", g.noise, 0, 100));
  if (v.contains("gradient")) { g.gradient = parse_style_gradient(host, v["gradient"]); }
  return g;
}

LayerInnerGlow parse_inner_glow(ScriptEngineHost& host, const QJsonObject& v) {
  keys(v, {"enabled", "blendMode", "color", "opacity", "choke", "size", "source", "technique", "range",
           "contour", "antiAliased", "jitter", "noise", "gradient"});
  LayerInnerGlow g;
  g.enabled = boolean(v, "enabled", true);
  g.blend_mode = parse_effect_blend_mode(v, "blendMode", g.blend_mode);
  if (v.contains("color")) { g.color = parse_style_color(string(v, "color")); }
  g.opacity = pct_to_unit(v, "opacity", g.opacity);
  g.choke = pct_to_unit(v, "choke", g.choke);
  g.size = static_cast<float>(number(v, "size", g.size, 0, 2000));
  g.source = static_cast<LayerInnerGlowSource>(style_choice(v, "source", {"center", "edge"}, static_cast<int>(g.source)));
  g.technique = static_cast<LayerGlowTechnique>(style_choice(v, "technique", {"softer", "precise"}, static_cast<int>(g.technique)));
  g.range = static_cast<float>(number(v, "range", g.range, 1, 100));
  if (v.contains("contour")) { g.contour = parse_style_contour(v["contour"]); }
  g.anti_aliased = boolean(v, "antiAliased", g.anti_aliased);
  g.jitter = static_cast<float>(number(v, "jitter", g.jitter, 0, 100));
  g.noise = static_cast<float>(number(v, "noise", g.noise, 0, 100));
  if (v.contains("gradient")) { g.gradient = parse_style_gradient(host, v["gradient"]); }
  return g;
}

LayerColorOverlay parse_color_overlay(const QJsonObject& v) {
  keys(v, {"enabled", "blendMode", "color", "opacity"});
  LayerColorOverlay c;
  c.enabled = boolean(v, "enabled", true);
  c.blend_mode = parse_effect_blend_mode(v, "blendMode", c.blend_mode);
  if (v.contains("color")) { c.color = parse_style_color(string(v, "color")); }
  c.opacity = pct_to_unit(v, "opacity", c.opacity);
  return c;
}

LayerGradientFill parse_gradient_overlay(ScriptEngineHost& host, const QJsonObject& v) {
  keys(v, {"enabled", "blendMode", "opacity", "gradient"});
  LayerGradientFill g;
  g.enabled = boolean(v, "enabled", true);
  g.blend_mode = parse_effect_blend_mode(v, "blendMode", g.blend_mode);
  g.opacity = pct_to_unit(v, "opacity", g.opacity);
  if (v.contains("gradient")) {
    g.gradient = parse_style_gradient(host, v["gradient"]);
  } else {
    g.gradient.color_stops = {{0, {0, 0, 0}}, {1, {255, 255, 255}}};
    g.gradient.alpha_stops = {{0, 1}, {1, 1}};
  }
  return g;
}

LayerStroke parse_style_stroke(ScriptEngineHost& host, const QJsonObject& v) {
  keys(v, {"enabled", "blendMode", "color", "opacity", "size", "position", "gradient", "overprint"});
  LayerStroke s;
  s.enabled = boolean(v, "enabled", true);
  s.blend_mode = parse_effect_blend_mode(v, "blendMode", s.blend_mode);
  if (v.contains("color")) { s.color = parse_style_color(string(v, "color")); }
  s.opacity = pct_to_unit(v, "opacity", s.opacity);
  s.size = static_cast<float>(number(v, "size", s.size, 0, 2000));
  s.position = static_cast<LayerStrokePosition>(style_choice(v, "position", {"outside", "inside", "center"}, static_cast<int>(s.position)));
  if (v.contains("gradient")) {
    s.uses_gradient = true;
    s.gradient = parse_style_gradient(host, v["gradient"]);
  }
  s.overprint = boolean(v, "overprint", s.overprint);
  return s;
}

LayerBevelEmboss parse_bevel(const QJsonObject& v) {
  keys(v, {"enabled", "highlightMode", "highlightColor", "highlightOpacity",
           "shadowMode", "shadowColor", "shadowOpacity", "angle", "altitude",
           "depth", "size", "direction", "useGlobalLight", "style", "technique",
           "soften", "glossContour", "glossAntiAliased", "contour"});
  LayerBevelEmboss b;
  b.enabled = boolean(v, "enabled", true);
  b.highlight_blend_mode = parse_effect_blend_mode(v, "highlightMode", b.highlight_blend_mode);
  if (v.contains("highlightColor")) { b.highlight_color = parse_style_color(string(v, "highlightColor")); }
  b.highlight_opacity = pct_to_unit(v, "highlightOpacity", b.highlight_opacity);
  b.shadow_blend_mode = parse_effect_blend_mode(v, "shadowMode", b.shadow_blend_mode);
  if (v.contains("shadowColor")) { b.shadow_color = parse_style_color(string(v, "shadowColor")); }
  b.shadow_opacity = pct_to_unit(v, "shadowOpacity", b.shadow_opacity);
  b.angle_degrees = static_cast<float>(number(v, "angle", b.angle_degrees, -360, 360));
  b.altitude_degrees = static_cast<float>(number(v, "altitude", b.altitude_degrees, 0, 90));
  b.depth = pct_to_unit(v, "depth", b.depth, 1.0, 1000.0);
  b.size = static_cast<float>(number(v, "size", b.size, 0, 250));
  b.direction_up = style_choice(v, "direction", {"up", "down"}, b.direction_up ? 0 : 1) == 0;
  b.use_global_light = boolean(v, "useGlobalLight", b.use_global_light);
  b.style = static_cast<BevelEmbossStyleKind>(style_choice(
      v, "style", {"inner-bevel", "outer-bevel", "emboss", "pillow-emboss", "stroke-emboss"}, static_cast<int>(b.style)));
  b.technique = static_cast<BevelTechnique>(style_choice(
      v, "technique", {"smooth", "chisel-hard", "chisel-soft"}, static_cast<int>(b.technique)));
  b.soften = static_cast<float>(number(v, "soften", b.soften, 0, 100));
  if (v.contains("glossContour")) { b.gloss_contour = parse_style_contour(v["glossContour"]); }
  b.gloss_anti_aliased = boolean(v, "glossAntiAliased", b.gloss_anti_aliased);
  if (v.contains("contour")) {
    const auto c = child_object(v, "contour");
    keys(c, {"enabled", "contour", "antiAliased", "range"});
    b.contour.enabled = boolean(c, "enabled", true);
    if (c.contains("contour")) { b.contour.contour = parse_style_contour(c["contour"]); }
    b.contour.anti_aliased = boolean(c, "antiAliased", b.contour.anti_aliased);
    b.contour.range = pct_to_unit(c, "range", b.contour.range, 1.0, 100.0);
  }
  return b;
}

LayerSatin parse_satin(const QJsonObject& v) {
  keys(v, {"enabled", "blendMode", "color", "opacity", "angle", "distance", "size", "invert", "contour", "antiAliased"});
  LayerSatin s;
  s.enabled = boolean(v, "enabled", true);
  s.blend_mode = parse_effect_blend_mode(v, "blendMode", s.blend_mode);
  if (v.contains("color")) { s.color = parse_style_color(string(v, "color")); }
  s.opacity = pct_to_unit(v, "opacity", s.opacity);
  s.angle_degrees = static_cast<float>(number(v, "angle", s.angle_degrees, -360, 360));
  s.distance = static_cast<float>(number(v, "distance", s.distance, 0, 2000));
  s.size = static_cast<float>(number(v, "size", s.size, 0, 2000));
  s.invert = boolean(v, "invert", s.invert);
  if (v.contains("contour")) { s.contour = parse_style_contour(v["contour"]); }
  s.anti_aliased = boolean(v, "antiAliased", s.anti_aliased);
  return s;
}

LayerStyle parse_layer_style_json(ScriptEngineHost& host, const QJsonObject& v) {
  keys(v, {"effectsVisible", "layerMaskHidesEffects", "vectorMaskHidesEffects",
           "blendInteriorElements", "blendClippedElements",
           "dropShadows", "innerShadows", "outerGlows", "innerGlows",
           "colorOverlays", "gradientOverlays", "gradientFills", "strokes", "bevels", "satins"});
  if (v.contains("gradientOverlays") && v.contains("gradientFills")) { invalid("gradientOverlays"); }
  LayerStyle s;
  s.effects_visible = boolean(v, "effectsVisible", s.effects_visible);
  s.layer_mask_hides_effects = boolean(v, "layerMaskHidesEffects", s.layer_mask_hides_effects);
  s.vector_mask_hides_effects = boolean(v, "vectorMaskHidesEffects", s.vector_mask_hides_effects);
  s.blend_interior_elements = boolean(v, "blendInteriorElements", s.blend_interior_elements);
  s.blend_clipped_elements = boolean(v, "blendClippedElements", s.blend_clipped_elements);
  parse_effect_list(v, "dropShadows", s.drop_shadows, parse_drop_shadow);
  parse_effect_list(v, "innerShadows", s.inner_shadows, parse_inner_shadow);
  parse_effect_list(v, "outerGlows", s.outer_glows, [&](const QJsonObject& o) { return parse_outer_glow(host, o); });
  parse_effect_list(v, "innerGlows", s.inner_glows, [&](const QJsonObject& o) { return parse_inner_glow(host, o); });
  parse_effect_list(v, "colorOverlays", s.color_overlays, parse_color_overlay);
  parse_effect_list(v, v.contains("gradientOverlays") ? QStringLiteral("gradientOverlays") : QStringLiteral("gradientFills"),
                    s.gradient_fills, [&](const QJsonObject& o) { return parse_gradient_overlay(host, o); });
  parse_effect_list(v, "strokes", s.strokes, [&](const QJsonObject& o) { return parse_style_stroke(host, o); });
  parse_effect_list(v, "bevels", s.bevels, parse_bevel);
  parse_effect_list(v, "satins", s.satins, parse_satin);
  return s;
}

QJsonObject layer_style_json(const LayerStyle& st) {
  QJsonArray drops, inners, oglows, iglows, cols, grads, strokes, bevels, satins;
  for (const auto& s : st.drop_shadows) {
    drops.append(QJsonObject{{"enabled", s.enabled}, {"blendMode", script_blend_mode_id(s.blend_mode)},
                             {"color", style_color_json(s.color)}, {"opacity", s.opacity * 100.0},
                             {"angle", s.angle_degrees}, {"distance", s.distance}, {"spread", s.spread * 100.0},
                             {"size", s.size}, {"layerConceals", s.layer_conceals}, {"useGlobalLight", s.use_global_light},
                             {"continuous", s.continuous}, {"fade", s.fade * 100.0},
                             {"contour", style_contour_json(s.contour)}, {"antiAliased", s.anti_aliased}, {"noise", s.noise}});
  }
  for (const auto& s : st.inner_shadows) {
    inners.append(QJsonObject{{"enabled", s.enabled}, {"blendMode", script_blend_mode_id(s.blend_mode)},
                              {"color", style_color_json(s.color)}, {"opacity", s.opacity * 100.0},
                              {"angle", s.angle_degrees}, {"distance", s.distance}, {"choke", s.choke * 100.0},
                              {"size", s.size}, {"useGlobalLight", s.use_global_light},
                              {"contour", style_contour_json(s.contour)}, {"antiAliased", s.anti_aliased}, {"noise", s.noise}});
  }
  for (const auto& g : st.outer_glows) {
    QJsonObject o{{"enabled", g.enabled}, {"blendMode", script_blend_mode_id(g.blend_mode)},
                  {"color", style_color_json(g.color)}, {"opacity", g.opacity * 100.0},
                  {"spread", g.spread * 100.0}, {"size", g.size},
                  {"technique", g.technique == LayerGlowTechnique::Precise ? "precise" : "softer"},
                  {"range", g.range}, {"contour", style_contour_json(g.contour)},
                  {"antiAliased", g.anti_aliased}, {"jitter", g.jitter}, {"noise", g.noise}};
    if (g.gradient) { o["gradient"] = style_gradient_json(*g.gradient); }
    oglows.append(o);
  }
  for (const auto& g : st.inner_glows) {
    QJsonObject o{{"enabled", g.enabled}, {"blendMode", script_blend_mode_id(g.blend_mode)},
                  {"color", style_color_json(g.color)}, {"opacity", g.opacity * 100.0},
                  {"choke", g.choke * 100.0}, {"size", g.size},
                  {"source", g.source == LayerInnerGlowSource::Center ? "center" : "edge"},
                  {"technique", g.technique == LayerGlowTechnique::Precise ? "precise" : "softer"},
                  {"range", g.range}, {"contour", style_contour_json(g.contour)},
                  {"antiAliased", g.anti_aliased}, {"jitter", g.jitter}, {"noise", g.noise}};
    if (g.gradient) { o["gradient"] = style_gradient_json(*g.gradient); }
    iglows.append(o);
  }
  for (const auto& c : st.color_overlays) {
    cols.append(QJsonObject{{"enabled", c.enabled}, {"blendMode", script_blend_mode_id(c.blend_mode)},
                            {"color", style_color_json(c.color)}, {"opacity", c.opacity * 100.0}});
  }
  for (const auto& g : st.gradient_fills) {
    grads.append(QJsonObject{{"enabled", g.enabled}, {"blendMode", script_blend_mode_id(g.blend_mode)},
                             {"opacity", g.opacity * 100.0}, {"gradient", style_gradient_json(g.gradient)}});
  }
  for (const auto& s : st.strokes) {
    QJsonObject o{{"enabled", s.enabled}, {"blendMode", script_blend_mode_id(s.blend_mode)},
                  {"color", style_color_json(s.color)}, {"opacity", s.opacity * 100.0}, {"size", s.size},
                  {"position", QStringList{"outside", "inside", "center"}.value(static_cast<int>(s.position), "outside")},
                  {"overprint", s.overprint}};
    if (s.uses_gradient) { o["gradient"] = style_gradient_json(s.gradient); }
    strokes.append(o);
  }
  for (const auto& b : st.bevels) {
    bevels.append(QJsonObject{{"enabled", b.enabled},
                              {"highlightMode", script_blend_mode_id(b.highlight_blend_mode)},
                              {"highlightColor", style_color_json(b.highlight_color)},
                              {"highlightOpacity", b.highlight_opacity * 100.0},
                              {"shadowMode", script_blend_mode_id(b.shadow_blend_mode)},
                              {"shadowColor", style_color_json(b.shadow_color)},
                              {"shadowOpacity", b.shadow_opacity * 100.0},
                              {"angle", b.angle_degrees}, {"altitude", b.altitude_degrees},
                              {"depth", b.depth * 100.0}, {"size", b.size},
                              {"direction", b.direction_up ? "up" : "down"},
                              {"useGlobalLight", b.use_global_light},
                              {"style", QStringList{"inner-bevel", "outer-bevel", "emboss", "pillow-emboss", "stroke-emboss"}.value(static_cast<int>(b.style), "inner-bevel")},
                              {"technique", QStringList{"smooth", "chisel-hard", "chisel-soft"}.value(static_cast<int>(b.technique), "smooth")},
                              {"soften", b.soften}, {"glossContour", style_contour_json(b.gloss_contour)},
                              {"glossAntiAliased", b.gloss_anti_aliased},
                              {"contour", QJsonObject{{"enabled", b.contour.enabled},
                                                      {"contour", style_contour_json(b.contour.contour)},
                                                      {"antiAliased", b.contour.anti_aliased},
                                                      {"range", b.contour.range * 100.0}}}});
  }
  for (const auto& s : st.satins) {
    satins.append(QJsonObject{{"enabled", s.enabled}, {"blendMode", script_blend_mode_id(s.blend_mode)},
                              {"color", style_color_json(s.color)}, {"opacity", s.opacity * 100.0},
                              {"angle", s.angle_degrees}, {"distance", s.distance}, {"size", s.size},
                              {"invert", s.invert}, {"contour", style_contour_json(s.contour)},
                              {"antiAliased", s.anti_aliased}});
  }
  return {{"effectsVisible", st.effects_visible},
          {"layerMaskHidesEffects", st.layer_mask_hides_effects},
          {"vectorMaskHidesEffects", st.vector_mask_hides_effects},
          {"blendInteriorElements", st.blend_interior_elements},
          {"blendClippedElements", st.blend_clipped_elements},
          {"dropShadows", drops}, {"innerShadows", inners}, {"outerGlows", oglows}, {"innerGlows", iglows},
          {"colorOverlays", cols}, {"gradientOverlays", grads}, {"strokes", strokes},
          {"bevels", bevels}, {"satins", satins}};
}

}  // namespace

QJSValue ScriptLayerObject::getLayerStyle() const {
  return guarded(host_, [&] {
    const auto* layer = read_layer();
    return layer != nullptr ? to_js(host_, layer_style_json(layer->layer_style())) : QJSValue();
  });
}

void ScriptLayerObject::setLayerStyle(const QJSValue& style) {
  guarded(host_, [&] {
    if (read_layer() == nullptr) { return; }
    auto parsed = parse_layer_style_json(host_, object(style));
    if (auto* layer = write_layer()) {
      const auto before = to_qrect(layer_render_bounds(std::as_const(*layer)));
      clear_layer_psd_style_source(*layer);
      layer->layer_style() = std::move(parsed);
      const auto after = to_qrect(layer_render_bounds(std::as_const(*layer)));
      host_.note_pixels_changed(session_id_, before.united(after), false);
      host_.note_structure_changed(session_id_);
    }
  });
}

void ScriptLayerObject::clearLayerStyle() {
  guarded(host_, [&] {
    if (auto* layer = write_layer()) {
      const auto before = to_qrect(layer_render_bounds(std::as_const(*layer)));
      clear_layer_psd_style_source(*layer);
      layer->layer_style() = {};
      host_.note_pixels_changed(session_id_, before, false);
      host_.note_structure_changed(session_id_);
    }
  });
}

}  // namespace patchy::ui
