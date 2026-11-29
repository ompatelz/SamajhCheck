/* Commands are opt-in and match a complete utterance, never text inside an answer. */
function ui(en, hi) { return language === 'hi' ? hi : en; }

let selectedPracticeSet = Math.max(0, Math.min(3, Number(localStorage.getItem('samj-practice-set')) || 0));

function enhanceHomeControls() {
  if (!$('.start-bar') || $('#practice-set')) return;
  const picker = document.createElement('div'); picker.className = 'practice-picker';
  const label = document.createElement('label'); label.htmlFor = 'practice-set';
  label.textContent = ui('Practice set', 'अभ्यास सेट');
  const select = document.createElement('select'); select.id = 'practice-set';
  const defaults = [
    {id:0,label:'Original conversation'}, {id:1,label:'Fresh practice · Set 1'},
    {id:2,label:'Fresh practice · Set 2'}, {id:3,label:'Fresh practice · Set 3'}
  ];
  const sets = health.practice_sets || defaults;
  sets.forEach(item => {
    const option = document.createElement('option'); option.value = String(item.id);
    option.textContent = language === 'hi' ? (item.id === 0 ? 'मूल बातचीत' : 'नया अभ्यास · सेट ' + item.id) : item.label;
    select.append(option);
  });
  select.value = String(selectedPracticeSet);
  select.onchange = () => { selectedPracticeSet = Number(select.value); localStorage.setItem('samj-practice-set', select.value); };
  picker.append(label, select); $('#start').before(picker);
}

/* A result event carries a cumulative snapshot. Rebuild it instead of appending
   repeated final segments, and keep the still-provisional tail when stopping. */
function readRecognitionResults(results) {
  const stable = [], provisional = [];
  for (let index = 0; index < results.length; index++) {
    const result = results[index], words = String(result?.[0]?.transcript || '').trim();
    if (words) (result.isFinal ? stable : provisional).push(words);
  }
  const finalText = stable.join(' '), interimText = provisional.join(' ');
  return {finalText, interimText, combined:[finalText, interimText].filter(Boolean).join(' ')};
}

function showTranscriptPreview(parts = {}, status = 'listening', provider = 'browser') {
  if (!state || state.phase === 'evidence' || !$('.voice-box')) return;
  let panel = $('#live-transcript');
  if (!panel) {
    panel = document.createElement('section'); panel.id = 'live-transcript'; panel.className = 'live-transcript';
    panel.setAttribute('aria-labelledby', 'transcript-heading');
    panel.innerHTML = '<div class="transcript-top"><h2 id="transcript-heading"></h2><span id="transcript-status" role="status" aria-live="polite"></span></div><div class="transcript-copy" tabindex="0"><div id="transcript-final-group"><span class="transcript-label" id="transcript-final-label"></span><p id="transcript-final" aria-live="polite" aria-atomic="true"></p></div><div id="transcript-interim-group"><span class="transcript-label" id="transcript-interim-label"></span><p id="transcript-interim" aria-live="off"></p></div><p id="transcript-placeholder"></p></div><p class="transcript-note" id="transcript-note"></p>';
    $('.voice-box').after(panel);
  }
  const states = {
    permission:ui('Microphone permission', 'माइक्रोफ़ोन की अनुमति'),
    listening:ui('Listening', 'सुन रहे हैं'),
    capturing:ui('Recording a clip', 'आवाज़ रिकॉर्ड हो रही है'),
    uploading:ui('Sending the clip', 'रिकॉर्डिंग भेज रहे हैं'),
    transcribing:ui('Waiting for transcription', 'लिखे हुए शब्दों का इंतज़ार'),
    ready:ui('Ready to review', 'देखकर जाँचो'),
    command:ui('Voice shortcut', 'आवाज़ वाला शॉर्टकट'),
    interrupted:ui('Not accepted as an answer', 'जवाब के रूप में नहीं लिया'),
    error:ui('Recording unavailable', 'रिकॉर्डिंग उपलब्ध नहीं')
  };
  panel.dataset.status = status; panel.dataset.provider = provider;
  $('#transcript-heading').textContent = provider === 'sarvam' ? ui('Clip transcription', 'रिकॉर्डिंग के शब्द') : ui('Live transcript', 'बोलते समय के शब्द');
  $('#transcript-status').textContent = states[status] || states.listening;
  $('#transcript-final-label').textContent = provider === 'sarvam' ? ui('Returned transcript', 'सेवा से मिले शब्द') : ui('Recognised words', 'पहचाने हुए शब्द');
  $('#transcript-interim-label').textContent = ui('Still changing — check carefully', 'अभी बदल सकते हैं — ध्यान से जाँचो');
  $('#transcript-final').textContent = parts.finalText || '';
  $('#transcript-interim').textContent = parts.interimText || '';
  $('#transcript-final-group').hidden = !parts.finalText;
  $('#transcript-interim-group').hidden = !parts.interimText;
  const empty = !parts.finalText && !parts.interimText;
  $('#transcript-placeholder').hidden = !empty;
  $('#transcript-placeholder').textContent = provider === 'sarvam'
    ? ui('This mode transcribes after you stop. It does not show live partial words.', 'इस मोड में रुकने के बाद शब्द मिलते हैं। बोलते समय अधूरे शब्द नहीं दिखते।')
    : ui('Your words will appear here. Your saved answer stays unchanged while you speak.', 'तुम्हारे शब्द यहाँ दिखेंगे। बोलते समय पिछला जवाब नहीं बदलेगा।');
  $('#transcript-note').textContent = ['interrupted','error'].includes(status)
    ? ui('Your previous answer and confirmation are unchanged. Try again in a quieter place, or type.', 'पिछला जवाब और पुष्टि नहीं बदले हैं। शांत जगह में फिर बोलो, या लिखो।')
    : status === 'command'
      ? ui('This was a spoken shortcut. It did not replace your mathematical answer.', 'यह आवाज़ वाला शॉर्टकट था। गणित वाला जवाब नहीं बदला।')
      : ui('These are recognised words, not a grade. Review the text and confirm what you meant.', 'ये सुने गए शब्द हैं, अंक नहीं। देखकर जाँचो और अपनी बात की पुष्टि करो।');
}

function parseVoiceCommand(text) {
  const value = text.normalize('NFKC').toLowerCase().trim().replace(/[.!?,।]+$/g, '').trim().replace(/\s+/g, ' ');
  const commands = {
    confirm: ['confirm', 'yes confirm', 'yes correct', 'yes that is right', 'हाँ सही है', 'हां सही है', 'हाँ यही कहा', 'हां यही कहा', 'पुष्टि करो', 'haan sahi hai'],
    repeat: ['repeat', 'repeat the question', 'say that again', 'फिर सुनाओ', 'दोबारा सुनाओ', 'phir sunao'],
    help: ['help', 'help me', 'i need help', 'मदद', 'मदद चाहिए', 'थोड़ी मदद चाहिए', 'madad chahiye'],
    continue: ['continue', 'i am ready', 'आगे बढ़ो', 'नए सवाल करो', 'aage badho'],
    finish: ['finish', 'finish for now', 'समाप्त करो', 'अभी समाप्त करो', 'samapt karo'],
    check: ['check my answer', 'check what i said', 'जवाब जाँचो', 'जवाब जांचो', 'jawab check karo']
  };
  return Object.keys(commands).find(key => commands[key].includes(value)) || null;
}

async function acceptVoiceText(text, inputMode, revision, sessionId) {
  if (state?.revision !== revision || session?.id !== sessionId || !text.trim()) return;
  const command = parseVoiceCommand(text);
  if (command) {
    showTranscriptPreview({finalText:text.trim()}, 'command', inputMode === 'sarvam-speech' ? 'sarvam' : 'browser');
    if (command === 'repeat') speakCurrent();
    else if (command === 'confirm' && draft) await confirm();
    else if (command === 'continue' && state.phase === 'repair') await action('continue');
    else if (command === 'help' && ['initial', 'probe', 'independent'].includes(state.phase)) await action('help');
    else if (command === 'finish') await action('finish');
    else if (command === 'check' && $('#answer')) await check();
    else toast(ui('That shortcut is not available at this step.', 'यह शॉर्टकट इस चरण पर उपलब्ध नहीं है।'));
    return;
  }
  if (!$('#answer')) return toast(ui('When ready, say continue or tap the button.', 'तैयार हो तो आगे बढ़ो बोलो, या बटन दबाओ।'));
  draft = null;
  $('#confirmation').innerHTML = '';
  $('#answer').value = text.trim();
  mode = inputMode;
}

function enhanceSessionControls() {
  if (!state || state.phase === 'evidence') return;
  if (!$('#mic') && $('#continue')) {
    const box = document.createElement('div');
    box.className = 'voice-box repair-voice';
    box.innerHTML = '<button class="mic" id="mic" aria-label="Record a voice command">' + micSVG + '</button><div class="voice-text"><strong id="record-title">' + ui('Say continue when ready.', 'तैयार हो तो आगे बढ़ो बोलो।') + '</strong><span id="record-status">' + ui('Tap the mic to speak.', 'माइक दबाकर बोलो।') + '</span></div>';
    $('#continue').before(box);
    $('#mic').onclick = toggleRecording;
  }
  if (!$('.mobile-progress')) {
    const index = state.phase === 'initial' ? 0 : ['probe', 'repair'].includes(state.phase) ? 1 : 2;
    const labels = language === 'hi' ? ['समझाओ', 'साथ समझें', 'खुद कोशिश करो'] : ['Explain', 'Explore', 'Try independently'];
    const list = document.createElement('ol');
    list.className = 'mobile-progress'; list.setAttribute('aria-label', 'Session progress');
    labels.forEach((label, i) => {
      const item = document.createElement('li');
      item.className = i === index ? 'active' : i < index ? 'done' : '';
      if (i === index) item.setAttribute('aria-current', 'step');
      item.innerHTML = '<span class="step-dot">' + (i < index ? '✓' : i + 1) + '</span>';
      item.append(document.createTextNode(label)); list.append(item);
    });
    $('.session-panel').prepend(list);
  }
  if (!$('#voice-hint')) {
    const hint = document.createElement('p'); hint.id = 'voice-hint'; hint.className = 'voice-command-hint';
    hint.textContent = ui('Press the mic, then say: repeat, help, check my answer, confirm, continue or finish. Shortcut: Alt + M.', 'माइक दबाकर बोलो: फिर सुनाओ, मदद, जवाब जाँचो, हाँ सही है, आगे बढ़ो या समाप्त करो। शॉर्टकट: Alt + M.');
    $('.voice-box').after(hint);
  }
  const available = speechProvider === 'sarvam' ? health.sarvam && navigator.mediaDevices && window.MediaRecorder : window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!available && $('#record-status')) $('#record-status').textContent = ui('Speech unavailable here. Type, or change speech settings.', 'यहाँ बोलकर जवाब उपलब्ध नहीं है। लिखो, या आवाज़ की सेटिंग बदलो।');
}

function enhanceEvidence() {
  if (!state || state.phase !== 'evidence') return;
  const record = state.evidence;
  const cards = Array.from(app.querySelectorAll('.evidence-event'));
  record.events.forEach((event, index) => {
    const card = cards[index]; if (!card) return;
    const appHelp = event.phase === 'repair' || event.input_mode === 'app';
    if (appHelp) {
      card.classList.add('app-assistance');
      card.querySelector('.event-top span').textContent = ui('Explanation shown by the app', 'ऐप ने यह समझाया');
      card.querySelector('.event-quote').textContent = event.text;
      card.querySelector('.event-mode').textContent = ui('App-provided explanation · not a learner answer', 'ऐप की समझाई बात · विद्यार्थी का जवाब नहीं');
    }
    const prompt = event['prompt_' + language] || event.prompt_en;
    if (prompt && !appHelp) {
      const question = document.createElement('p'); question.className = 'event-question'; question.textContent = prompt;
      card.querySelector('.event-quote').before(question);
    }
    const feedback = document.createElement('details'); feedback.className = 'event-feedback ' + (event.verdict || 'uncertain');
    const names = {correct:ui('Answer and reasoning align', 'जवाब और कारण मेल खाते हैं'),incorrect:ui('Worth another look', 'एक बार और समझें'),mixed:ui('Reasoning needs clarification', 'कारण साफ़ करना है'),uncertain:ui('Not enough clear evidence', 'अभी साफ़ प्रमाण नहीं'),help:ui('Help in this session', 'इस बातचीत में मदद')};
    const badge = document.createElement('summary'); badge.className = 'feedback-badge'; badge.textContent = (names[event.verdict] || names.uncertain) + ui(' · View explanation', ' · कारण देखें'); feedback.append(badge);
    const detail = event['feedback_' + language] || event.feedback_en;
    if (detail) { const paragraph = document.createElement('p'); paragraph.textContent = detail; feedback.append(paragraph); }
    if (event.expected_answer && event.verdict !== 'help') { const expected = document.createElement('p'); expected.className = 'expected-answer'; expected.textContent = ui('Mathematical answer: ', 'गणित वाला जवाब: ') + displayAnswer(event.expected_answer); feedback.append(expected); }
    card.append(feedback);
  });
  const stats = app.querySelectorAll('.stat-value');
  if (stats[2]) stats[2].textContent = record.events.filter(event => ['initial', 'probe', 'independent'].includes(event.phase)).length;
  const firstLabel = app.querySelector('.stat-label'); if (firstLabel) firstLabel.textContent = ui('Checks with clear reasoning', 'साफ़ कारण वाले सवाल');
  if (language === 'hi' && record.next_activity_hi) $('.next-card p:last-child').textContent = record.next_activity_hi;
}

document.addEventListener('keydown', event => {
  if (event.altKey && event.code === 'KeyM' && !$('#settings').open && state && state.phase !== 'evidence') { event.preventDefault(); toggleRecording(); }
});

let printDetailState=[];
window.addEventListener('beforeprint',()=>{
  printDetailState=Array.from(document.querySelectorAll('.event-feedback')).map(node=>[node,node.open]);
  printDetailState.forEach(([node])=>node.open=true);
});
window.addEventListener('afterprint',()=>printDetailState.forEach(([node,open])=>node.open=open));
