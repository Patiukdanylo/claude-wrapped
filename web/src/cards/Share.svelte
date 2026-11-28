<script>
  // The share card is drawn by Python (numbers only, no prompt text). Save it as SVG, or as a PNG drawn locally.
  import Card from "./Card.svelte";
  let { share } = $props();
  let status = $state("");

  const save = (blob, name) => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = name; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };
  const svgBlob = () => new Blob([share], { type: "image/svg+xml" });
  function png() {
    const img = new Image(), url = URL.createObjectURL(svgBlob());
    img.onload = () => {
      const cv = document.createElement("canvas");
      cv.width = img.naturalWidth || 1080; cv.height = img.naturalHeight || 1350;
      cv.getContext("2d").drawImage(img, 0, 0, cv.width, cv.height);
      URL.revokeObjectURL(url);
      cv.toBlob(b => { if (b) { save(b, "claude-wrapped.png"); status = "Saved claude-wrapped.png"; } });
    };
    img.onerror = () => { status = "Your browser blocked the PNG. Save as SVG instead."; };
    img.src = url;
  }
</script>

<Card id="share" ground="black">
  <p class="kicker">Your card</p>
  <h2 class="vf">Numbers only. Share it anywhere.</h2>
  <div class="frame">{@html share}</div>
  <div class="actions">
    <button type="button" onclick={png}>Save as PNG</button>
    <button type="button" class="ghost" onclick={() => { save(svgBlob(), "claude-wrapped.svg"); status = "Saved claude-wrapped.svg"; }}>Save as SVG</button>
    <span class="note" role="status">{status}</span>
  </div>
</Card>

<style>
  .frame { display: grid; justify-items: start; }
  .frame :global(svg) { width: min(440px, 100%); height: auto; border-radius: 20px; box-shadow: 0 30px 80px rgba(0, 0, 0, .5), 0 0 0 1.5px rgba(247, 245, 239, .16); }
  .actions { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; }
  button { font: 650 16px var(--font); border-radius: 999px; padding: 12px 20px; cursor: pointer; border: 2px solid var(--fg); background: var(--fg); color: var(--ground); }
  button.ghost { background: transparent; color: var(--fg); }
</style>
