/* Commands are opt-in and match a complete utterance, never text inside an answer. */
function ui(en, hi) { return language === 'hi' ? hi : en; }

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
