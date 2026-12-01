// SPDX-FileCopyrightText: 2026 Vitor Mattos
// SPDX-License-Identifier: AGPL-3.0-or-later
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const unsafe = /(?:^|\s)--(?:no-sandbox|disable-setuid-sandbox|disable-seccomp-filter-sandbox|disable-namespace-sandbox|single-process|no-zygote)(?:\s|=|$)/;
export function evaluateSandbox({browserArguments, sandboxPage, rendererStatus, distinctRendererUserNamespace}) {
 const problems = [];
 if (unsafe.test(browserArguments)) problems.push('unsafe flags');
 if (!/Namespace Sandbox\s*[:\-]?\s*Yes\b/i.test(sandboxPage)) problems.push('namespace sandbox not confirmed');
 if (!/Seccomp-BPF sandbox\s*[:\-]?\s*Yes\b/i.test(sandboxPage)) problems.push('seccomp-BPF sandbox not confirmed');
 if (!/\bSeccomp:\s*2\b/m.test(rendererStatus)) problems.push('renderer seccomp inactive');
 if (!/\bNoNewPrivs:\s*1\b/m.test(rendererStatus)) problems.push('renderer no_new_privs inactive');
 if (!distinctRendererUserNamespace) problems.push('renderer user namespace is not distinct');
 return {ok: problems.length === 0, problems};
}
function info(pid) {
 return {status: fs.readFileSync(`/proc/${pid}/status`, 'utf8'),userns: fs.readlinkSync(`/proc/${pid}/ns/user`)};
}
function descendants(pid) {
 const procs = [];
 for (const dir of fs.readdirSync('/proc')) {
  if (!/^\d+$/.test(dir)) continue;
  try {
   const status=fs.readFileSync(`/proc/${dir}/status`, 'utf8');
   procs.push({pid:Number(dir),ppid:Number(status.match(/^PPid:\s*(\d+)/m)?.[1] ?? -1),
    status,cmd:fs.readFileSync(`/proc/${dir}/cmdline`, 'utf8').replace(/\0/g,' ')});
  } catch {}
 }
 const ids=new Set([pid]); let changed=true;
 while(changed){changed=false;for(const p of procs)if(ids.has(p.ppid)&&!ids.has(p.pid)){ids.add(p.pid);changed=true;}}
 return procs.filter(p=>ids.has(p.pid));
}
export async function verifyInstalledWec() {
 assert.ok(process.getuid && process.getuid()!==0,'non-root is mandatory');
 const root=process.env.WEC_NPM_ROOT;
 assert.ok(root?.startsWith('/'),'WEC_NPM_ROOT required');
 const puppeteer=createRequire(`${root}/package.json`)('puppeteer');
 const binary=puppeteer.executablePath();
 assert.ok(fs.existsSync(binary),'WEC Chromium binary missing');
 const browser=await puppeteer.launch({executablePath:binary,headless:true});
 try {
  const pid=browser.process()?.pid; assert.ok(pid,'browser PID unavailable');
  const page=await browser.newPage();
  await page.goto('chrome://sandbox');
  const sandboxPage=await page.evaluate(()=>document.body?.innerText??'');
  const fixture=await browser.newPage();
  await fixture.goto('data:text/html,<title>synthetic probe</title>');
  const ps=descendants(pid);
  const renderers=ps.filter(p=>p.cmd.includes('--type=renderer'));
  assert.ok(renderers.length>0,'renderer subprocesses not found');
  const browserInfo=info(pid);
  for (const renderer of renderers) {
   const rendererInfo=info(renderer.pid);
   const report=evaluateSandbox({browserArguments:ps.map(p=>p.cmd).join(' '),
    sandboxPage,rendererStatus:rendererInfo.status,
    distinctRendererUserNamespace:rendererInfo.userns!==browserInfo.userns});
   assert.ok(report.ok,`renderer sandbox rejection: ${report.problems.join(', ')}`);
  }
  return {verified:true,chromiumVersion:browser.version(),nodeVersion:process.version,
   sandbox:{namespace:true,seccompBpf:true,rendererNoNewPrivs:true,distinctUserNamespace:true,rendererCount:renderers.length}};
 } finally {await browser.close();}
}
if(process.argv[1]&&fileURLToPath(import.meta.url)===process.argv[1]){
 verifyInstalledWec().then(r=>console.log(JSON.stringify(r,null,2))).catch(e=>{
  console.error('WEC sandbox verification failed:',e.message);process.exitCode=1;
 });
}
