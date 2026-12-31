const{chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs');
(async()=>{const mode=process.argv[2],VD=+process.argv[3];const b=await chromium.launch();
const mk=async()=>{const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.setContent(fs.readFileSync('scene.html','utf8')+`<script>var VD=${VD},VT=${fs.readFileSync('timings.json','utf8')}</script>`);return p};
const shot=(p,t)=>p.evaluate(t=>{draw(t);return c.toDataURL('image/jpeg',.94)},t).then(s=>Buffer.from(s.split(',')[1],'base64'));
if(mode=='s'){const p=await mk();let i=0;for(const t of[2,7,9.6,16.3,19,22,31.9,34,39.5,41.3,44.6,49])fs.writeFileSync(`s${String(i++).padStart(2,'0')}.jpg`,await shot(p,t))}
else{const ps=await Promise.all([1,2,3,4].map(mk));const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-i','song.wav','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',process.argv[4]||'night-shift-sunrise.mp4'],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<1500;i+=4)for(const u of await Promise.all(ps.map((p,k)=>shot(p,(i+k)/30))))if(!f.stdin.write(u))await new Promise(r=>f.stdin.once('drain',r));
f.stdin.end();await new Promise(r=>f.on('close',r))}
await b.close()})()
