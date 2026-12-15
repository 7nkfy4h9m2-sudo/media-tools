import assert from 'node:assert/strict';
import {readFileSync, readdirSync} from 'node:fs';
import {Script} from 'node:vm';
import {deflateRawSync} from 'node:zlib';

const read = name => readFileSync(name, 'utf8');
for (const file of readdirSync('.').filter(name => name.endsWith('.html'))) {
  for (const [,body] of read(file).matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi))
    new Script(body, {filename:file});
}
for (const file of ['zip-pdf.html', 'image-numbering.html']) {
  const body = read(file).split('<script id="mt-zip">')[1].split('</script>')[0];
  const zip = new Function(body + '\nreturn MtZip;')();
  const input = Buffer.from('media tools');
  for (const method of [0,8]) {
    const header = Buffer.alloc(30);
    header.writeUInt32LE(0x04034b50);
    const payload = method ? deflateRawSync(input) : input;
    const blob = new Blob([header,payload]);
    const entry = {method, flags:0, originalSize:input.length, compressedSize:payload.length, localOffset:0};
    assert.deepEqual(Buffer.from(await zip.readEntry(blob,entry)),input);
    if (method) {
      for (const delta of [-1,1])
        await assert.rejects(zip.readEntry(blob,{...entry,originalSize:input.length+delta}),/크기/);
    }
  }
}
const html = read('m3u8-mp4.html');
const body = html.slice(html.indexOf('const redact ='),html.indexOf("/* ---------- 스트림 분석 UI"));
let reply;
const mock = async (url,options) => {
  assert.equal(options.credentials,'omit');
  assert.equal(options.referrerPolicy,'no-referrer');
  return reply();
};
const api = new Function('fetch','location', body + '\nreturn {fetchBuf,received,redact,loadPlaylist};')(mock,{protocol:'https:'});
const url = 'https://example.invalid/media?token=private';
assert.equal(api.redact(url),'[주소 생략]');
const {signal} = new AbortController();
reply = () => new Response('abc');
assert.equal((await api.fetchBuf(url,null,signal)).length,3);
await assert.rejects(api.fetchBuf(url,null,signal,false,2),/한도/);
api.received.set(signal,2**30-2);
await assert.rejects(api.fetchBuf(url,null,signal),/1 GiB/);
reply = () => new Response('abc',{headers:{'Content-Length':'9000000'}});
await assert.rejects(api.loadPlaylist(url),/한도/);
reply = () => new Response('#EXTM3U\n#EXTINF:2,\na.ts\n#EXT-X-ENDLIST\n');
assert.equal((await api.loadPlaylist(url)).segs[0].uri,'https://example.invalid/a.ts');
console.log('HTML scripts, ZIP and HLS checks passed');
