const picturedLessons = {
  U: ['Share a roti', 'Which piece is bigger?', 'roti'],
  P: ['Colour a tile', 'How much is shaded?', 'tile'],
  W: ['Split a chocolate bar', 'Is half always the same size?', 'chocolate']
};

function lessonPicture(kind) {
  return '<span class="lesson-picture '+kind+'" aria-hidden="true"><i></i><i></i></span>';
}

function renderLessonShelf() {
  const cards = Object.entries(picturedLessons).map(([key, [title, question, picture]]) =>
    '<button class="lesson-tile" data-topic="'+key+'" aria-pressed="'+(objective===key)+'">'+
    lessonPicture(picture)+'<strong>'+title+'</strong><span>'+question+'</span></button>'
  ).join('');
  return '<div class="lesson-shelf">'+cards+
    '<a class="lesson-tile" href="/static/hundred.html">'+lessonPicture('squares')+
    '<strong>Play with decimals</strong><span>Fill a hundred-square grid &#8594;</span></a></div>';
}

function bindRoti() {
  const demo = document.querySelector('#roti-demo');
  function split(n) {
    demo.style.setProperty('--slice', (360/n)+'deg');
    const caption = document.querySelector('#roti-caption');
    caption.textContent='One of '+n+' equal pieces';
    demo.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',Number(b.value)===n));
  }
  demo.querySelectorAll('button').forEach(b=>b.onclick=()=>split(Number(b.value)));
}

function rotiWorkshop() {
  return '<section class="workshop"><div><h1>How big is<br><em>your share?</em></h1><p>Cut a roti into equal pieces. Watch what happens to your piece when you make more cuts.</p></div>'+
    '<figure id="roti-demo"><div class="roti-wheel" aria-hidden="true"></div><figcaption id="roti-caption" aria-live="polite">One of 2 equal pieces</figcaption>'+
    '<div role="group" aria-label="Cut the roti">'+[2,4,8].map(n=>'<button aria-pressed="'+(n===2)+'" value="'+n+'">'+n+' pieces</button>').join('')+'</div></figure></section>';
}
