/* SamajhCheck: real browser speech, explicit confirmation, server-owned state. */
const $=s=>document.querySelector(s);
const app=$('#app');
const escapeHTML=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const uuid=()=>crypto.randomUUID();
const topics={U:{title:'Bigger number, smaller piece?',subtitle:'Compare fractions. Explain what makes a share bigger.',description:'Unit fractions & equal shares',number:'01'},P:{title:'A piece of the whole',subtitle:'Look beyond the number of pieces to the area they cover.',description:'Equal parts & selected area',number:'02'},W:{title:'Same fraction, different whole',subtitle:'Compare portions when the original wholes change.',description:'Portions & whole sizes',number:'03'}};
const labels={lt:'Left is smaller',eq:'They are equal',gt:'Left is larger',need_sizes:'Need the whole sizes'};
const hindiLabels={lt:'बायाँ छोटा है',eq:'दोनों बराबर हैं',gt:'बायाँ बड़ा है',need_sizes:'पूरी रोटी का वज़न चाहिए'};
let objective='U',language=localStorage.getItem('samj-language')||'hi',session=null,state=null,draft=null,selected=null,mode='typed',busy=false,recording=false,recognition=null,speechEpoch=0,recorder=null,mediaStream=null,recordTimer=null,health={},autoSpeak=localStorage.getItem('samj-auto-speak')!=='false',speechProvider=localStorage.getItem('samj-provider')||'browser';
const micSVG='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="8" y="2" width="8" height="13" rx="4"/><path d="M5 10v2a7 7 0 0 0 14 0v-2M12 19v3m-4 0h8"/></svg>';
const frac=v=>{const [n,d]=String(v).split('/');return d?`<span class="fraction" aria-label="${escapeHTML(n)} over ${escapeHTML(d)}"><span>${escapeHTML(n)}</span><span>${escapeHTML(d)}</span></span>`:escapeHTML(v)};
function toast(text){$('#toast').textContent=text;$('#toast').hidden=false;setTimeout(()=>$('#toast').hidden=true,4500)}
function fail(text){const e=$('#error');if(e){e.textContent=text;e.hidden=false;}else toast(text)}
function setBusy(value){busy=value;app.setAttribute('aria-busy',String(value));app.querySelectorAll('button').forEach(b=>b.disabled=value);for(const selector of ['#check','#confirm']){const button=$(selector);if(button)button.disabled=Boolean(value||recording||recognition);}}
async function api(path,method='GET',body) {
  const headers={};
  if(body!==undefined)headers['Content-Type']='application/json';
  if(session)headers.Authorization='Bearer '+session.token;
  const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),28000);
  try {
    const response=await fetch('/api'+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body),signal:controller.signal});
    let data;
    try {data=await response.json();}catch{throw Error(ui('The server could not respond. Your written answer is still here.','सर्वर से जवाब नहीं मिला। तुम्हारा लिखा जवाब यहीं है।'));}
    if(!response.ok) {
      const error=Error(typeof data.detail==='string'?data.detail:ui('Please check your answer and try again.','जवाब देखकर फिर कोशिश करो।'));
      error.status=response.status;throw error;
    }
    return data;
  } catch(error) {
    if(error.name==='AbortError'||error.name==='TimeoutError')throw Error(ui('That took too long. Your answer is preserved. Try again; confirmed answers are not counted twice.','समय लग रहा है। जवाब यहीं है। फिर कोशिश करो; एक पुष्टि दो बार नहीं गिनी जाएगी।'));
    if(error instanceof TypeError)throw Error(ui('Connection unavailable. Keep this page open and try again.','कनेक्शन नहीं मिला। पेज खुला रहने दो और फिर कोशिश करो।'));
    throw error;
  } finally {clearTimeout(timer);}
}
function speak(text){if(!('speechSynthesis'in window)){toast('Spoken playback is unavailable. The full question is on screen.');return}stopSpeaking();const utterance=new SpeechSynthesisUtterance(text);utterance.lang=language==='hi'?'hi-IN':'en-IN';utterance.rate=.92;const voices=speechSynthesis.getVoices();const voice=voices.find(v=>v.lang.toLowerCase().startsWith(language==='hi'?'hi':'en'));if(voice)utterance.voice=voice;else if(language==='hi')toast('No Hindi voice found on this device. You can still read the question.');utterance.onerror=e=>{if(e.error!=='interrupted'&&e.error!=='canceled')toast('Playback unavailable; use the visible question.')};speechSynthesis.speak(utterance)}
function stopSpeaking(){if('speechSynthesis'in window)speechSynthesis.cancel()}
function questionSpeech(){if(!state)return'';if(state.phase==='repair')return state.repair[language];return state.item?(state.item['speech_'+language]||state.item['prompt_'+language]||state.item.prompt_en):''}
function speakCurrent(){speak(questionSpeech())}
function topicIcon(kind){return `<span class="mini-strip">${Array.from({length:kind==='U'?6:kind==='P'?4:3},(_,i)=>`<i class="${i===0?'on':''}" ${kind==='P'&&i===3?'style="flex:2"':''}></i>`).join('')}</span>`}
function home(){stopRecording(true);stopSpeaking();state=null;draft=null;app.innerHTML=`<div class="home">${session?'<div class="session-recovery"><span>You have a saved session on this browser.</span><button class="secondary" id="resume">Continue your session →</button></div>':''}<section class="hero"><div><p class="eyebrow"><span class="dot"></span>A LITTLE CONVERSATION. A CLEARER UNDERSTANDING.</p><h1>You know more<br>than you can<br><em>put into words.</em></h1><p class="intro">Let’s find out together. Explain a little maths in your own words. See what clicks, work through what doesn’t.</p><span class="pill">No perfect English needed. Just your thinking.</span></div><div class="hero-art" aria-label="An example of thinking aloud about fractions"><div class="art-top"><span>THINK OUT LOUD</span><i>समझ के बोलो।</i></div><div class="bubble">“Eight bada hai… toh <b>one-eighth</b> bhi?”</div><div class="art-fractions">${frac('1/6')}<span class="or">or</span>${frac('1/8')}</div><p class="art-caption">A right answer is a start.<br>Your reason tells the rest of the story.</p><div class="art-lines" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div></div></section><section><div class="section-heading"><h2>Where shall we begin?</h2><span>ONE IDEA · ABOUT 3–5 MINUTES</span></div><div class="topic-grid">${Object.entries(topics).map(([key,t])=>`<button class="topic ${objective===key?'selected':''}" data-topic="${key}" aria-pressed="${objective===key}"><span class="topic-index">FRACTIONS / ${t.number}</span><span class="arrow">↗</span><div class="topic-icon">${topicIcon(key)}</div><h3>${t.title}</h3><p>${t.subtitle}</p></button>`).join('')}</div><div class="start-bar"><div class="language-picker"><label for="language">Let’s talk in</label><select id="language"><option value="hi" ${language==='hi'?'selected':''}>हिन्दी / Hinglish</option><option value="en" ${language==='en'?'selected':''}>English</option></select></div><button class="primary" id="start">Start a conversation <span>→</span></button></div><p class="small">Microphone only when you choose. You can type, too. A focused learning prototype—not a graded exam.</p><div class="error" id="error" hidden></div></section></div>`;app.querySelectorAll('[data-topic]').forEach(b=>b.onclick=()=>{objective=b.dataset.topic;home()});$('#language').onchange=e=>{language=e.target.value;localStorage.setItem('samj-language',language)};$('#start').onclick=start;if($('#resume'))$('#resume').onclick=resume;enhanceHomeControls();}
async function start(){if(busy)return;setBusy(true);try{if(session){await api('/sessions/'+session.id,'DELETE');session=null;sessionStorage.removeItem('samj-session')}const data=await api('/sessions','POST',{objective,language,practice_set:selectedPracticeSet});session={id:data.id,token:data.token};sessionStorage.setItem('samj-session',JSON.stringify(session));update(data)}catch(e){fail(e.message)}finally{setBusy(false)}}
async function resume(){if(busy)return;setBusy(true);try{update(await api('/sessions/'+session.id))}catch(error){if(error.status===404){session=null;sessionStorage.removeItem('samj-session');home()}fail(error.message)}finally{setBusy(false)}}
function update(data){stopRecording(true);state=data;selectedPracticeSet=Number(data.practice_set)||0;objective=state.objective;language=state.language;draft=null;selected=null;mode='typed';render();enhanceSessionControls();if(state.phase==='evidence')enhanceEvidence();if(autoSpeak&&state.phase!=='evidence')setTimeout(speakCurrent,100)}
function visual(item,repair=false){if(item.kind==='selected_fraction'){const total=item.areas.reduce((a,b)=>a+b,0);return `<div class="unit-grid" role="img" aria-label="${escapeHTML(item.areas.length)} regions, ${total} unit squares; outlined shaded regions are selected">${item.areas.map((area,i)=>`<div class="unit-region ${item.selected.includes(i)?'shaded':''}" style="flex:${area}">${Array.from({length:area},()=>'<span class="unit-square">1</span>').join('')}</div>`).join('')}</div><p class="legend">Each small square is one area unit. Striped regions are selected.</p>`}if(repair&&item.kind==='compare_number'){return `<div class="repair-strips">${[item.left,item.right].map((v,row)=>{const [n,d]=v.split('/').map(Number);return `<div class="strip-row"><span>${frac(v)}</span><div class="strip">${Array.from({length:d},(_,i)=>`<button class="${i<n?'selected':''}" aria-label="Select piece ${i+1} of ${d}" data-piece="${row}-${i}"></button>`).join('')}</div></div>`}).join('')}<p class="legend">Tap a piece to shade it. Both strips have the same total length.</p></div>`}return `<div class="comparison"><div>${frac(item.left)}${item.kind==='compare_quantity'?`<div class="mass-label">of ${item.whole_left===null?'unknown':item.whole_left+' g'} roti</div>`:''}</div><span class="versus">or</span><div>${frac(item.right)}${item.kind==='compare_quantity'?`<div class="mass-label">of ${item.whole_right===null?'unknown':item.whole_right+' g'} roti</div>`:''}</div></div>`}
function side(){const active=state.phase==='initial'?0:state.phase==='probe'||state.phase==='repair'?1:2;return `<aside class="session-side"><button class="back" id="back">← All conversations</button><p class="eyebrow">FRACTIONS / ${topics[objective].number}</p><h2>${topics[objective].title}</h2><p class="small">A little space to think, explain and try again.</p><ol class="steps">${['Explain your thinking','Explore the idea','Try it independently'].map((t,i)=>`<li class="${i===active?'active':i<active?'done':''}"><span class="step-dot">${i<active?'✓':i+1}</span>${t}</li>`).join('')}</ol><p class="small side-note">Pauses are welcome.<br>So are “I’m not sure” and<br>“Can we try that again?”</p></aside>`}
function render(){if(state.phase==='evidence')return evidence();const repair=state.phase==='repair',independent=state.phase==='independent';const heading=repair?(language==='hi'?'एक साथ समझते हैं।':'Let’s make it click.'):(state.item['prompt_'+language]||state.item.prompt_en);app.innerHTML=`<div class="session-layout">${side()}<section class="session-panel"><div class="session-top"><p class="eyebrow">${repair?'A LITTLE HELP':independent?'YOUR TURN / '+state.independent_index+' OF 2':state.phase==='probe'?'A DIFFERENT WAY TO LOOK':'LET’S HEAR YOUR THINKING'}</p><button class="text-button" id="finish">Finish for now</button></div><div class="question-card"><div class="question-label">${topics[objective].description.toUpperCase()}</div><h1 class="${language==='hi'?'hindi':''}">${escapeHTML(heading)}</h1>${repair?`<p class="repair-copy">${escapeHTML(state.repair[language])}</p>`:''}${visual(state.item,repair)}<button class="replay" id="replay">▷ ${language==='hi'?'फिर से सुनें':'Hear that again'}</button><p class="prompt-note" role="status">${escapeHTML(state.message)}</p>${repair?`<button class="primary" id="continue">${language==='hi'?'नए सवाल करें':'Try two fresh questions'} <span>→</span></button>`:`<div class="voice-box"><button class="mic" id="mic" aria-label="Start recording your answer">${micSVG}</button><div class="voice-text"><strong id="record-title">${language==='hi'?'बोलकर समझाओ।':'Tell me what you think.'}</strong><span id="record-status">Tap the mic to speak. Tap again to stop.</span></div></div><div class="answer-area"><label for="answer">YOUR WORDS · EDIT ANYTHING WE MISHEARD</label><textarea id="answer" placeholder="${language==='hi'?'अपना जवाब और कारण बोलो, या यहाँ लिखो…':'Speak, or write your answer and reason here…'}" maxlength="1800"></textarea><div class="choice-row" id="choices">${state.item.kind==='selected_fraction'?'<input id="fraction-answer" aria-label="Your fraction answer, such as 1/4" placeholder="Fraction, e.g. 1/4" style="max-width:180px;padding:9px;border:1px solid #cdd4c7;border-radius:5px">':Object.entries(language==='hi'?hindiLabels:labels).filter(([k])=>k!=='need_sizes'||state.item.kind==='compare_quantity').map(([key,label])=>`<button class="choice" data-choice="${key}" aria-pressed="false">${label}</button>`).join('')}</div><div class="answer-actions"><button class="text-button" id="help">${language==='hi'?'थोड़ी मदद चाहिए':'I’d like a little help'}</button><button class="primary" id="check">${language==='hi'?'जवाब जाँचें':'Check what I said'} <span>→</span></button></div><div id="confirmation"></div></div>`}<div class="error" id="error" role="alert" hidden></div><div class="speech-status" id="speech-status">${escapeHTML(health.interpreter||'Guided interpretation')} · ${speechProvider==='sarvam'?'Sarvam speech':'Browser speech'} · session expires after 24 hours without updates</div></div></section></div>`;$('#replay').onclick=speakCurrent;$('#finish').onclick=()=>action('finish');if($('#back'))$('#back').onclick=home;if(repair){$('#continue').onclick=()=>action('continue');app.querySelectorAll('[data-piece]').forEach(b=>b.onclick=()=>{b.classList.toggle('selected');b.setAttribute('aria-pressed',b.classList.contains('selected'))})}else{$('#mic').onclick=toggleRecording;$('#answer').oninput=()=>{draft=null;$('#confirmation').innerHTML='';mode='typed'};$('#check').onclick=check;$('#help').onclick=()=>action('help');app.querySelectorAll('[data-choice]').forEach(b=>b.onclick=()=>{selected=b.dataset.choice;app.querySelectorAll('[data-choice]').forEach(x=>{x.classList.toggle('active',x===b);x.setAttribute('aria-pressed',x===b)});draft=null;$('#confirmation').innerHTML=''});if($('#fraction-answer'))$('#fraction-answer').oninput=()=>{selected=$('#fraction-answer').value;draft=null;$('#confirmation').innerHTML=''}}}
async function action(name){if(busy)return;stopRecording(true);stopSpeaking();setBusy(true);try{update(await api('/sessions/'+session.id+'/'+name,'POST',{revision:state.revision}))}catch(e){fail(e.message)}finally{setBusy(false)}}
function displayAnswer(value){if(!value)return language==='hi'?'जवाब साफ़ नहीं हुआ।':'The comparison is not clear yet.';return (language==='hi'?hindiLabels:labels)[value]||String(value)}
async function check(){if(busy)return;stopRecording();stopSpeaking();const text=$('#answer').value.trim();if(!text){fail('Please explain your answer first. A short reason in your own words is enough.');return}setBusy(true);try{const result=await api('/sessions/'+session.id+'/interpretations','POST',{text,revision:state.revision,selected_answer:selected||null,input_mode:mode});draft=result;const i=result.interpretation;if(i.request_help){await actionAfterBusy('help');return}$('#confirmation').innerHTML=`<div class="confirm-box"><h3>${language==='hi'?'क्या मैंने सही समझा?':'Did I hear you correctly?'}</h3><blockquote>“${escapeHTML(text)}”</blockquote><div class="confirm-answer">${escapeHTML(displayAnswer(i.answer))}</div><div class="answer-actions"><button class="text-button" id="edit">${language==='hi'?'नहीं, बदलना है':'Let me change that'}</button><button class="primary" id="confirm">${i.answer?(language==='hi'?'हाँ, यही कहा':'Yes, that’s what I said'):(language==='hi'?'फिर कोशिश करें':'Try to clarify')} →</button></div></div>`;$('#edit').onclick=()=>{$('#confirmation').innerHTML='';draft=null;$('#answer').focus()};$('#confirm').onclick=confirm;$('#confirmation').scrollIntoView({behavior:'smooth',block:'nearest'});}catch(e){fail(e.message)}finally{setBusy(false)}}
async function actionAfterBusy(name){busy=false;await action(name)}
async function confirm(){if(busy||!draft)return;setBusy(true);try{update(await api('/sessions/'+session.id+'/answers','POST',{draft_id:draft.draft_id,event_id:(draft.event_id ||= uuid()),revision:state.revision}))}catch(e){fail(e.message)}finally{setBusy(false)}}
function recordingUI(on){recording=on;const b=$('#mic');if(b){b.classList.toggle('recording',on);b.setAttribute('aria-label',on?'Stop recording':'Start recording');$('#record-title').textContent=on?(language==='hi'?'सुन रहे हैं…':'Listening…'):(language==='hi'?'बोलकर समझाओ।':'Tell me what you think.');$('#record-status').textContent=on?'Speak naturally. Tap again when you’re done.':'Tap the mic to speak. Tap again to stop.'}for(const selector of ['#check','#confirm']){const button=$(selector);if(button)button.disabled=Boolean(on||busy||recognition);}}
function stopRecording(discard=false){if(discard)speechEpoch++;if(recognition){try{recognition.stop()}catch{}if(discard)recognition=null}if(recorder&&recorder.state==='recording')recorder.stop();if(mediaStream){mediaStream.getTracks().forEach(t=>t.stop());mediaStream=null}clearTimeout(recordTimer);recordingUI(false)}
async function toggleRecording() {
  if (recording) return stopRecording();
  if (busy || !state || state.phase === 'evidence') return;
  stopSpeaking();
  if (speechProvider === 'sarvam') return recordSarvam();
  const Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Speech) return fail(ui('Speech is unavailable here. Try Chrome/Edge or type your answer.', 'यहाँ बोलकर जवाब उपलब्ध नहीं है। Chrome/Edge आज़माओ, या लिखो।'));
  const epoch = ++speechEpoch, revision = state.revision, sessionId = session.id;
  const initialAnswer = $('#answer')?.value ?? null;
  const current = new Speech(); recognition = current;
  current.lang = language === 'hi' ? 'hi-IN' : 'en-IN';
  current.interimResults = true; current.continuous = false;
  let parts = {finalText:'', interimText:'', combined:''}, failed = false, ended = false;
  current.onstart = () => {
    if (epoch !== speechEpoch) return;
    recordingUI(true); showTranscriptPreview(parts, 'listening', 'browser');
  };
  current.onresult = event => {
    if (epoch !== speechEpoch || state?.revision !== revision || session?.id !== sessionId || failed) return;
    parts = readRecognitionResults(event.results);
    showTranscriptPreview(parts, 'listening', 'browser');
  };
  current.onerror = event => {
    if (epoch !== speechEpoch) return;
    failed = true; clearTimeout(recordTimer); recordingUI(false);
    showTranscriptPreview(parts, 'interrupted', 'browser');
    const messages = {
      'not-allowed':ui('Microphone permission was denied. Allow access in browser settings or type.', 'माइक्रोफ़ोन की अनुमति नहीं मिली। सेटिंग में अनुमति दो, या लिखो।'),
      'audio-capture':ui('No microphone was found. Connect one or type.', 'माइक्रोफ़ोन नहीं मिला। जोड़ो, या लिखो।'),
      'network':ui('The speech service could not connect. Your previous answer and confirmation are unchanged.', 'आवाज़ की सेवा से कनेक्शन नहीं मिला। पिछला जवाब और पुष्टि नहीं बदले हैं।'),
      'no-speech':ui('No clear speech was heard. Try again closer to the microphone in a quieter place.', 'साफ़ आवाज़ नहीं मिली। शांत जगह में माइक्रोफ़ोन के पास आकर फिर बोलो।'),
      'aborted':ui('Recording was interrupted. Your previous answer is unchanged.', 'रिकॉर्डिंग रुक गई। पिछला जवाब नहीं बदला है।')
    };
    fail(messages[event.error] || ui('Speech stopped. Retry or type your answer.', 'आवाज़ रुक गई। फिर बोलो, या लिखो।'));
  };
  current.onend = async () => {
    if (epoch !== speechEpoch || ended) return;
    ended = true; clearTimeout(recordTimer);
    if (recognition === current) recognition = null;
    recordingUI(false);
    if (failed) return;
    if (!parts.combined) {
      showTranscriptPreview(parts, 'interrupted', 'browser');
      return toast(ui('No transcript yet. Your previous answer is unchanged.', 'अभी शब्द नहीं मिले। पिछला जवाब नहीं बदला है।'));
    }
    showTranscriptPreview(parts, 'ready', 'browser');
    if (initialAnswer !== null && $('#answer')?.value !== initialAnswer && !parseVoiceCommand(parts.combined)) {
      $('#transcript-note').textContent = ui('Your typed correction was kept. The recognised transcript is above for review.', 'तुम्हारा लिखा सुधार रखा गया है। सुने गए शब्द ऊपर जाँचने के लिए हैं।');
      return;
    }
    await acceptVoiceText(parts.combined, 'browser-speech', revision, sessionId);
  };
  try {
    current.start();
    recordTimer = setTimeout(() => stopRecording(), 25000);
  } catch {
    failed = true; if (recognition === current) recognition = null; recordingUI(false); showTranscriptPreview(parts, 'error', 'browser');
    fail(ui('Could not start recording. Your previous answer is unchanged.', 'रिकॉर्डिंग शुरू नहीं हुई। पिछला जवाब नहीं बदला है।'));
  }
}

async function recordSarvam() {
  const revision = state.revision, sessionId = session.id, epoch = ++speechEpoch;
  const initialAnswer = $('#answer')?.value ?? null;
  if (!health.sarvam) return fail(ui('Sarvam needs a server key. Choose browser speech or type.', 'Sarvam की कुंजी सेट नहीं है। ब्राउज़र की आवाज़ चुनो, या लिखो।'));
  if (!navigator.mediaDevices || !window.MediaRecorder) return fail(ui('Recording needs a supported browser on localhost or HTTPS.', 'रिकॉर्डिंग के लिए localhost या HTTPS पर समर्थित ब्राउज़र चाहिए।'));
  let stream, clipFailed = false;
  showTranscriptPreview({}, 'permission', 'sarvam');
  setBusy(true);
  try {
    stream = await navigator.mediaDevices.getUserMedia({audio: {
      noiseSuppression: {ideal:true}, echoCancellation: {ideal:true},
      autoGainControl: {ideal:true}, channelCount: {ideal:1}
    }});
    if (epoch !== speechEpoch || state?.revision !== revision || session?.id !== sessionId) {
      stream.getTracks().forEach(track => track.stop()); return;
    }
    mediaStream = stream;
    const mime = ['audio/webm;codecs=opus','audio/ogg;codecs=opus','audio/mp4','audio/webm'].find(type => MediaRecorder.isTypeSupported(type));
    const clip = mime ? new MediaRecorder(stream, {mimeType:mime}) : new MediaRecorder(stream);
    recorder = clip;
    const chunks = [];
    clip.ondataavailable = event => { if (event.data.size) chunks.push(event.data); };
    clip.onerror = () => {
      clipFailed = true; clearTimeout(recordTimer); recordingUI(false);
      stream.getTracks().forEach(track => track.stop());
      if (epoch === speechEpoch) {
        showTranscriptPreview({}, 'interrupted', 'sarvam');
        fail(ui('Audio recording failed. Your previous answer is unchanged.', 'आवाज़ रिकॉर्ड नहीं हुई। पिछला जवाब नहीं बदला है।'));
      }
    };
    clip.onstop = async () => {
      stream.getTracks().forEach(track => track.stop());
      if (mediaStream === stream) mediaStream = null;
      if (recorder === clip) recorder = null;
      if (epoch !== speechEpoch || clipFailed) return;
      clearTimeout(recordTimer); recordingUI(false);
      const audio = new Blob(chunks, {type:clip.mimeType});
      if (!audio.size) {
        showTranscriptPreview({}, 'interrupted', 'sarvam');
        return fail(ui('No audio was captured. Check your microphone and try again.', 'आवाज़ नहीं मिली। माइक्रोफ़ोन जाँचकर फिर कोशिश करो।'));
      }
      const form = new FormData(); form.append('audio', audio, 'answer');
      form.append('language', language === 'hi' ? 'hi-IN' : 'en-IN');
      showTranscriptPreview({}, 'uploading', 'sarvam');
      setBusy(true);
      const controller = new AbortController(), timer = setTimeout(() => controller.abort(), 30000);
      try {
        const response = await fetch('/api/transcriptions', {method:'POST', body:form, signal:controller.signal});
        const data = await response.json();
        if (!response.ok) throw Error(data.detail || 'Transcription failed. Try again.');
        if (epoch === speechEpoch && state?.revision === revision && session?.id === sessionId) {
          const text = String(data.text || '').trim();
          if (!text) throw Error('No clear speech was returned. Your previous answer is unchanged.');
          showTranscriptPreview({finalText:text}, 'ready', 'sarvam');
          if (initialAnswer !== null && $('#answer')?.value !== initialAnswer && !parseVoiceCommand(text)) {
            $('#transcript-note').textContent = ui('Your typed correction was kept. The returned transcript is above for review.', 'तुम्हारा लिखा सुधार रखा गया है। सेवा से मिले शब्द ऊपर जाँचने के लिए हैं।');
            return;
          }
          setBusy(false); await acceptVoiceText(text, 'sarvam-speech', revision, sessionId);
        }
      } catch (error) {
        if (epoch === speechEpoch) showTranscriptPreview({}, 'interrupted', 'sarvam');
        fail(error.name === 'AbortError' ? ui('Transcription timed out. Your previous answer is unchanged. Retry or type.', 'लिखे हुए शब्द आने में समय लगा। पिछला जवाब नहीं बदला। फिर बोलो, या लिखो।') : error.message);
      } finally { clearTimeout(timer); setBusy(false); }
    };
    clip.start(); recordingUI(true); showTranscriptPreview({}, 'capturing', 'sarvam');
    recordTimer = setTimeout(() => stopRecording(), 25000);
  } catch {
    stream?.getTracks().forEach(track => track.stop());
    if (epoch === speechEpoch) showTranscriptPreview({}, 'error', 'sarvam');
    fail(ui('Could not record audio. Check permission or type your answer.', 'आवाज़ रिकॉर्ड नहीं हुई। अनुमति जाँचो, या लिखकर जवाब दो।'));
  } finally { setBusy(false); }
}
function evidence(){stopRecording(true);stopSpeaking();const e=state.evidence;const passed=e.status==='independent_checks_passed',unclear=e.status==='not_enough_independent_evidence';const title=passed?'Look what you worked out.':unclear?'A little more to explore.':'A good place to keep going.';const summary=passed?'You answered these two fresh questions correctly, with consistent reasoning.':unclear?'We don’t have enough clear independent evidence yet. That’s a useful place to start.':'One or more independent answers showed something worth practising.';app.innerHTML=`<div class="evidence-wrap"><div class="evidence-header"><p class="eyebrow">YOUR LEARNING RECORD</p><h1>${title}</h1><p class="small">${summary}</p><span class="pill">${escapeHTML(topics[objective].description)}</span></div><div class="evidence-summary"><div><div class="stat-value">${e.attempted?e.correct+' / '+e.attempted:'—'}</div><div class="stat-label">Independent checks correct</div></div><div><div class="stat-value">${e.assistance_count}</div><div class="stat-label">Help moments</div></div><div><div class="stat-value">${e.events.filter(x=>x.phase!=='help').length}</div><div class="stat-label">Answers explored</div></div></div><div class="section-heading"><h2>Your thinking, step by step.</h2></div><div class="evidence-list">${e.events.length?e.events.map(event=>`<article class="evidence-event"><div class="event-top"><span>${escapeHTML(event.phase==='help'?'Help requested':event.phase==='independent'?'Independent attempt':event.phase==='probe'?'Follow-up':'First explanation')}</span><span>${escapeHTML(event.item_id)} ${event.assisted?'· ASSISTED':''}</span></div><p class="event-quote">“${escapeHTML(event.text)}”</p><p class="event-mode">${escapeHTML(event.input_mode==='browser-speech'?'Browser speech transcript':event.input_mode==='sarvam-speech'?'Sarvam speech transcript':event.input_mode==='control'?'Session control':'Typed / edited response')}${event.interpretation.answer?' · Confirmed answer: '+escapeHTML(displayAnswer(event.interpretation.answer)):''}</p></article>`).join(''):'<p class="small">No answers recorded. You can begin again whenever you’re ready.</p>'}</div><div class="next-card"><p class="eyebrow">A SMALL NEXT STEP</p><p>${escapeHTML(e.next_activity)}</p></div><p class="small">${escapeHTML(e.limitation)}</p><div class="evidence-actions"><button class="primary" id="another">Try another conversation →</button><button class="secondary" id="export">Download record</button><button class="secondary" id="print">Print / PDF</button></div><div style="text-align:center"><button class="text-button" id="delete">Delete this session and its answers</button></div><div class="error" id="error" hidden></div></div>`;$('#another').onclick=home;$('#export').onclick=()=>{const blob=new Blob([JSON.stringify(e,null,2)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='SamajhCheck-learning-record.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};$('#print').onclick=()=>window.print();$('#delete').onclick=async()=>{setBusy(true);try{await api('/sessions/'+session.id,'DELETE');session=null;sessionStorage.removeItem('samj-session');home();toast('Session and answers deleted.')}catch(err){fail(err.message)}finally{setBusy(false)}};}
$('#settings-button').onclick=$('#privacy-button').onclick=()=>{$('#settings').showModal();$('#provider-info').textContent=health.sarvam?'Sarvam is available. Select it for Hinglish transcription with device noise suppression and echo cancellation where supported.':'Browser speech needs a supported browser and a network connection. Sarvam is not configured.';$('#interpreter-info').textContent='Answer interpretation: '+(health.interpreter||'guided local interpretation')+'. Guided mode recognises a limited set of explicit mathematical phrases and asks when unsure.'};$('#speech-provider').value=speechProvider;$('#speech-provider').onchange=e=>{speechProvider=e.target.value;localStorage.setItem('samj-provider',speechProvider)};$('#auto-speak').checked=autoSpeak;$('#auto-speak').onchange=e=>{autoSpeak=e.target.checked;localStorage.setItem('samj-auto-speak',autoSpeak);if(!autoSpeak)stopSpeaking()};window.addEventListener('pagehide',()=>{stopRecording(true);stopSpeaking()});
(async()=>{try{health=await api('/health')}catch{}try{session=JSON.parse(sessionStorage.getItem('samj-session'))}catch{}home()})();
