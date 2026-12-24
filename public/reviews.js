'use strict';
(() => {
  const get = id => document.getElementById(id);
  const form = get('review-form'), endpoint = get('community').dataset.endpoint;
  const result = get('review-result'), send = form.querySelector('button');
  const gallery = get('projects'), grid = gallery.querySelector('.projects'), dialog = get('viewer');
  dialog.querySelector('p').before(document.createElement('img'));
  const opened = Date.now();
  form.hidden = false;
  if (endpoint) get('photos').hidden = false;
  else {
    send.textContent = 'Prepare review by text';
    get('photo-guide').textContent += ' Add photos in your messaging app and tap Send to finish. Your phone number stays private.';
  }
  grid.addEventListener('click', e => {
    const image = e.target.closest('button')?.querySelector('img');
    if (!image) return;
    dialog.querySelector('img').src = image.src;
    dialog.querySelector('img').alt = dialog.querySelector('p').textContent = image.alt;
    dialog.showModal();
  });
  dialog.querySelector('button').onclick = () => dialog.close();
  dialog.addEventListener('close', () => dialog.querySelector('img').removeAttribute('src'));

  async function jpeg(file) {
    if (file.size > 10000000 || !/^image\/(jpeg|png|webp)$/.test(file.type)) throw Error();
    const photo = await createImageBitmap(file);
    const canvas = document.createElement('canvas');
    const scale = Math.min(1,1600 / Math.max(photo.width,photo.height));
    canvas.width = Math.round(photo.width*scale);
    canvas.height = Math.round(photo.height*scale);
    canvas.getContext('2d').drawImage(photo,0,0,canvas.width,canvas.height);
    photo.close();
    const image = canvas.toDataURL('image/jpeg',0.82).split(',')[1];
    if (!image || image.length > 1500000) throw Error();
    return image;
  }
  form.onsubmit = async event => {
    event.preventDefault();
    const data = new FormData(form);
    const review = {display:data.get('display').trim(), body:data.get('body').trim(),
      rating:Number(data.get('rating')), website:data.get('website'), permission:data.has('permission'),
      elapsed:Date.now()-opened, images:[]};
    if (!review.display || review.body.length < 10 || review.website) {
      result.textContent='Please enter your display name and at least 10 characters of feedback.';
      return;
    }
    if (!endpoint) {
      const draft = 'Revision Tree review • '+review.display+' • '+review.rating+'/5\n'+review.body+
        '\nI had this experience and give permission to publish my display name, review and photos.';
      result.textContent = 'Draft prepared. Send it in Messages to submit. If it didn’t open, text your review to 505-301-0830.';
      const ios = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform==='MacIntel' && navigator.maxTouchPoints>1);
      location.href = 'sms:+15053010830'+(ios?'&':'?')+'body='+encodeURIComponent(draft);
      return;
    }
    send.disabled=true;
    result.textContent='Preparing review…';
    try {
      const files = form.elements.images.files;
      if (files.length>2) throw Error();
      for (const file of files) review.images.push(await jpeg(file));
    } catch {
      result.textContent='Use up to two smaller JPG, PNG or WebP photos (10 MB each), or send without photos.';
      send.disabled=false;
      return;
    }
    result.textContent='Sending review…';
    try {
      const response = await fetch(endpoint,{method:'POST',body:JSON.stringify(review),credentials:'omit',signal:AbortSignal.timeout(30000)});
      const answer = await response.json();
      if (!response.ok || !answer.ok) {
        result.textContent='Review declined. Check for links or contact details, or try later. You can also text Robert.';
        return;
      }
      form.reset();
      result.textContent='Thank you. Your review was received and is awaiting moderation.';
    } catch {
      result.textContent='We could not confirm receipt. Please text Robert at 505-301-0830 before resubmitting.';
    } finally { send.disabled=false; }
  };
  function add(tag,parent,text) {
    const element=document.createElement(tag);
    element.textContent=text;
    parent.append(element);
    return element;
  }
  let page = 0;
  async function load() {
    get('older').disabled=true;
    try {
      const response=await fetch(endpoint+'?page='+page,{credentials:'omit',signal:AbortSignal.timeout(20000)});
      const list=await response.json();
      for (const item of list.reviews) {
        const card=add('article',get('testimonials'),'');
        add('strong',card,item.rating+'/5 '+'★'.repeat(item.rating));
        add('blockquote',card,item.body);
        add('p',card,item.display+' · '+item.date+' · Website');
        for (const src of item.images) {
          const button=add('button',grid,'');
          const image=document.createElement('img');
          image.alt='Project photo shared by '+item.display+' · '+item.date;
          image.src='data:image/jpeg;base64,'+src;
          image.loading='lazy';
          button.append(image);
          add('span',button,image.alt);
          gallery.hidden=false;
        }
      }
      get('older').hidden=!list.more;
      get('reviews-status').textContent='';
      page++;
    } catch { get('reviews-status').textContent='Website reviews are temporarily unavailable.'; }
    finally { get('older').disabled=false; }
  }
  get('older').onclick=load;
  if (endpoint) load();
})();
