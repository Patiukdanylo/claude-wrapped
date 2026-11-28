import { mount } from "svelte";
import "./app.css";
import App from "./App.svelte";

const D = JSON.parse(document.getElementById("data").textContent);
const share = document.getElementById("sharecard").textContent;
const only = /[#&]only=([\w-]+)/.exec(location.hash)?.[1] ?? null;  // one card alone, for screenshots

mount(App, { target: document.getElementById("app"), props: { D, share, only } });
