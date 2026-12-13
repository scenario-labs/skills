// channel: bridge | handoff
// checked: live 27.0
var c = AEK.core.comp(ARGS.comp);
return AEX.shapes.strokes(c, { width: ARGS.width || 2, cap: ARGS.cap || "round", join: ARGS.join || "round", scaleAware: true });
