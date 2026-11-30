const lesson = document.querySelector('#lesson');
const language = document.querySelector('#lang');
const questions = [[25,30],[8,8]];
const answers = [];
let stage = 'explore', amount = 40;
const t = (en,hi) => language.value === 'hi' ? hi : en;
function grid(n,label) {
  const cells = Array.from({length:100},(_,i)=>i<n?'<i class="on"></i>':'<i></i>').join('');
  return '<figure><figcaption>'+label+'</figcaption><div class="grid" role="img" aria-label="'+n+' / 100">'+cells+'</div><p>'+n+' / 100</p></figure>';
}
function action(label,fn) {
  const button=document.createElement('button');
  button.textContent=label; button.onclick=fn; lesson.append(button);
}
function render() {
  document.documentElement.lang=language.value==='hi'?'hi-Latn':'en';
  document.querySelector('#title').textContent=t('Decimals and percentages','Decimals aur percentages');
  if(stage==='explore') {
    lesson.innerHTML='<h2>'+t('Compare two equal wholes','Do barabar wholes compare karo')+'</h2><p>'+t('Each grid has 100 equal squares. Move the slider until the two shaded areas match.','Har grid mein 100 barabar khaane hain. Slider hilaao jab tak dono rang waale hisse barabar hon.')+'</p><div class="pair"></div><label for="amount">'+t('Change the decimal','Decimal badlo')+'</label><input id="amount" type="range" min="0" max="100" value="'+amount+'"><p id="relation" aria-live="polite"></p>';
    const draw = () => {
      lesson.querySelector('.pair').innerHTML=grid(amount,String(amount/100))+grid(35,'35%');
      lesson.querySelector('#relation').textContent=(amount/100)+' '+(amount===35?'=':amount>35?'>':'<')+' 35%';
    };
    lesson.querySelector('input').oninput=e=>{ amount=Number(e.target.value);draw(); };
    draw();action(t('Try two questions','Do sawaal karo'),()=>{stage='quiz';render();});
  } else if(stage==='quiz') {
    const [left,right]=questions[answers.length];
    lesson.innerHTML='<p>'+t('Independent practice','Khud practice karo')+' '+(answers.length+1)+' / 2</p><h2>'+left/100+' &nbsp; ? &nbsp; '+right+'%</h2><p>'+t('Which value is larger? Say why to yourself, then choose.','Kaunsi value badi hai? Pehle wajah bolo, phir chuno.')+'</p>';
    [[1,t('Left','Baayi taraf')],[0,t('Equal','Barabar')],[-1,t('Right','Daayi taraf')]].forEach(([v,label])=>action(label,()=>{answers.push(v);if(answers.length===questions.length)stage='review';render();}));
  } else {
    lesson.innerHTML='<h2>'+t('Review your two answers','Apne do jawaab dekho')+'</h2>';
    questions.forEach(([a,b],i)=>{
      const expected=Math.sign(a-b), symbol=v=>v===0?'=':v>0?'&gt;':'&lt;';
      const card=document.createElement('section');
      card.innerHTML='<h3>'+t('Question','Sawaal')+' '+(i+1)+'</h3><p>'+t('Your choice','Tumhara jawaab')+': '+a/100+' '+symbol(answers[i])+' '+b+'%. '+t('Compare hundredths','Sau mein hisse compare karo')+': '+a+'/100 '+symbol(expected)+' '+b+'/100.</p><div class="pair">'+grid(a,String(a/100))+grid(b,b+'%')+'</div>';
      lesson.append(card);
    });
    action(t('Explore again','Phir dekho'),()=>{answers.length=0;stage='explore';render();});
  }
}
language.onchange=render;render();
