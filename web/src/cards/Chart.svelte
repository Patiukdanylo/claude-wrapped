<script>
  // A 3D relief chart. `build` comes from lib/charts.js; `label` is what a screen reader hears.
  import { relief } from "../lib/relief.js";
  let { build, label, orbit = false, max = null } = $props();
</script>

<div class="chart" role="img" aria-label={label} style:max-width={max} use:relief={{ build, orbit }}></div>
