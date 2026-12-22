// The whole list of what the page may ask the desktop app for.
"use strict";
const { contextBridge, ipcRenderer } = require("electron");
const call = k => (...a) => ipcRenderer.invoke("dk:" + k, ...a); let st = {}; try { st = JSON.parse(atob(process.argv.find(a => a.startsWith("--fml=")).slice(6))); } catch (e) {}
contextBridge.exposeInMainWorld("__fmlApp", { start: st, fullscreen: call("fullscreen"), zoom: call("zoom"), quit: call("quit"), copy: call("copy"), achieve: call("achieve"), keyboard: call("keyboard"), modLook: call("mods.look"), modFiles: call("mods.files"), modOpen: call("mods.open"), modGet: call("mods.get"), modPick: call("mods.pick"), modPut: call("mods.put"), modRemove: call("mods.remove"), modPublish: call("mods.publish"),
  on: (k, f) => { if (["fullscreen", "stale", "publish"].includes(k)) ipcRenderer.on("dk:" + k, (_, v) => f(v)); } });
