// Global motion switches. `reduced`: the viewer asked for less motion. `settled`: draw every chart in its final
// state from a fixed eye (screenshots with #only=, print).
export const motion = {
  reduced: typeof matchMedia !== "undefined" && matchMedia("(prefers-reduced-motion: reduce)").matches,
  settled: false,
};
