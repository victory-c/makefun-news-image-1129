// SPDX-License-Identifier: MIT
// Development-only CDP smoke test: Node standard library, no Playwright package.
import {spawn} from 'node:child_process';
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';

const [executable, destination] = process.argv.slice(2);
if (!executable || !destination) {
  throw new Error('Usage: node tools/browser_check.mjs <chromium executable> <screenshot dir>');
}
const out = resolve(destination);
await mkdir(out, {recursive: true});
const profile = resolve(out, `browser-profile-${process.pid}`);
const child = spawn(executable, [
  '--headless', '--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage',
  '--no-first-run', '--disable-background-networking', '--disable-component-update',
  '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank',
], {stdio: ['ignore', 'ignore', 'pipe']});
let errors = '';
child.stderr.on('data', chunk => { errors += chunk.toString(); });
let ws;
let serial = 0;
const pending = new Map();
const events = [];
try {
  let endpoint;
  for (let n = 0; n < 200; n++) {
    if (child.exitCode !== null) throw new Error(`Browser exited: ${errors}`);
    try {
      const [port, path] = (await readFile(resolve(profile,'DevToolsActivePort'),'utf8')).trim().split('\n');
      endpoint = `ws://127.0.0.1:${port}${path}`;
      break;
    } catch { await new Promise(r => setTimeout(r,50)); }
  }
  if (!endpoint) throw new Error(`Browser never became ready: ${errors}`);
  ws = new WebSocket(endpoint);
  await new Promise((ok, bad) => {
    ws.addEventListener('open',ok,{once:true});
    ws.addEventListener('error',bad,{once:true});
  });
  ws.addEventListener('message',event => {
    const value = JSON.parse(event.data);
    if (value.id) {
      const handler = pending.get(value.id);
      pending.delete(value.id);
      if (value.error) handler.reject(new Error(JSON.stringify(value.error)));
      else handler.resolve(value.result);
    } else events.push(value);
  });
  function call(method, params = {}, sessionId) {
    return new Promise((resolve,reject) => {
      const id = ++serial;
      const timeout = setTimeout(() => reject(new Error(`Timeout: ${method}`)),15000);
      pending.set(id, {
        resolve: result => { clearTimeout(timeout); resolve(result); },
        reject: err => { clearTimeout(timeout); reject(err); },
      });
      ws.send(JSON.stringify({id,method,params,sessionId}));
    });
  }
  const version = await call('Browser.getVersion');
  const {targetId} = await call('Target.createTarget',{url:'about:blank'});
  const {sessionId} = await call('Target.attachToTarget',{targetId,flatten:true});
  const cdp = (method,params) => call(method,params,sessionId);
  await cdp('Page.enable');
  await cdp('Runtime.enable');
  await cdp('Network.enable');
  await cdp('Network.emulateNetworkConditions',{
    offline:true,latency:0,downloadThroughput:0,uploadThroughput:0,
  });
  const html = resolve(fileURLToPath(new URL('.',import.meta.url)),'preview.html');
  const results = [];
  for (const size of [1024,300]) {
    await cdp('Emulation.setDeviceMetricsOverride',{
      width:size,height:size,deviceScaleFactor:1,mobile:false,
    });
    const eventStart = events.length;
    await cdp('Page.navigate',{url:pathToFileURL(html).href});
    let loaded = false;
    for (let retry = 0; retry < 200; retry++) {
      loaded = events.slice(eventStart).some(e => e.method === 'Page.loadEventFired');
      if (loaded) break;
      await new Promise(r => setTimeout(r, 25));
    }
    assert.equal(loaded,true,'Page load event must precede image decoding');
    const {result,exceptionDetails} = await cdp('Runtime.evaluate',{
      expression:`(async () => {
        const img = document.querySelector('img');
        await img.decode();
        return {naturalWidth:img.naturalWidth,naturalHeight:img.naturalHeight,
          width:img.getBoundingClientRect().width,
          overflow:document.documentElement.scrollWidth > innerWidth};
      })()`,awaitPromise:true,returnByValue:true,
    });
    assert.equal(exceptionDetails,undefined,JSON.stringify(exceptionDetails));
    assert.equal(result.value.naturalWidth,1024);
    assert.equal(result.value.naturalHeight,1024);
    assert.equal(result.value.width,size);
    assert.equal(result.value.overflow,false);
    const screenshot = await cdp('Page.captureScreenshot',{format:'png',fromSurface:true});
    await writeFile(resolve(out,`browser-${size}.png`),Buffer.from(screenshot.data,'base64'));
    results.push({viewport:size,...result.value});
  }
  const failures = events.filter(e => e.method === 'Runtime.exceptionThrown' || e.method === 'Network.loadingFailed');
  assert.equal(failures.length,0,JSON.stringify(failures));
  console.log(JSON.stringify({browser:version.product,offline:true,results,errors:failures.length},null,2));
  await call('Browser.close');
} finally {
  ws?.close();
  child.kill('SIGTERM');
}
