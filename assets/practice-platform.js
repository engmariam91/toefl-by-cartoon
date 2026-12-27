(()=>{'use strict';
const path=location.pathname;
const configs={
'/practice/reading-inference':{title:'تدريب الاستدلال في القراءة',total:5,kind:'inference',intro:'اقرأ النص الأكاديمي باللغة الإنجليزية، ثم اختر الاستنتاج الذي تدعمه الأدلة. ستظهر لك الإجابة الصحيحة وشرحها بالعربية بعد كل سؤال.'},
'/practice/reading-main-idea':{title:'تدريب الفكرة الرئيسية والتفاصيل',total:5,kind:'main',intro:'تدرّب على تحديد الفكرة الرئيسية والتفاصيل ومعاني المفردات في السياق. الأسئلة باللغة الإنجليزية كما في الاختبار، مع توضيح عربي للإجابات.'},
'/practice/toefl-complete-the-words':{title:'تدريب Complete the Words في TOEFL',total:10,kind:'completeWords',intro:'أكمل الحروف الناقصة في نص أكاديمي قصير وفق نمط Complete the Words في صيغة TOEFL iBT الحالية، ثم راجع التفسير العربي لكل كلمة.'},
'/practice/toefl-read-daily-life':{title:'تدريب Read in Daily Life في TOEFL',total:6,kind:'dailyLife',intro:'اقرأ إعلانات ورسائل وجداول قصيرة من مواقف الحياة الجامعية واليومية، ثم أجب عن أسئلة الفكرة والتفاصيل والاستدلال مع شرح عربي.'},
'/practice/toefl-grammar-mini-test':{title:'اختبار قواعد اللغة الإنجليزية',total:5,kind:'grammar',intro:'اختبر قواعد اللغة الإنجليزية المهمة لاختبار TOEFL. أجب عن الأسئلة الخمسة ثم راجع سبب صحة كل إجابة باللغة العربية.'},
'/practice/toefl-listening-practice':{title:'اختبار الاستماع في TOEFL',total:8,kind:'listening',intro:'استمع إلى المحادثة الجامعية والمحاضرة الأكاديمية دون قراءة النص أولًا. أجب عن الأسئلة ثم راجع التفسير بالعربية والنص المكتوب.'},
'/practice/toefl-reading-mock-test':{title:'اختبار قراءة تجريبي شامل',total:10,kind:'mock',intro:'اختبار قراءة أكاديمية من عشرة أسئلة متنوعة. ابدأ المؤقت عند الاستعداد، ثم أرسل إجاباتك لمراجعة النتيجة والتفسيرات العربية.'},
'/practice/toefl-speaking-practice':{title:'تدريب التحدث والتقييم الذاتي',total:6,kind:'speaking',intro:'سجّل إجابتك باللغة الإنجليزية، ثم قيّم أداءك وفق ستة معايير واضحة. النتيجة تقييم ذاتي للتعلّم وليست درجة TOEFL رسمية.'},
'/practice/toefl-writing-practice':{title:'تدريب الكتابة والتقييم الذاتي',total:7,kind:'writing',intro:'اكتب إجابتك باللغة الإنجليزية، ثم راجعها وفق سبعة معايير. احصل على نتيجة مراجعة ذاتية واحفظ مسودتك على جهازك.'}
};
const cfg=configs[path.replace(/\.html$/,'')]||configs[path];
if(!cfg)return;
document.documentElement.lang='ar';document.documentElement.dir='rtl';
const key='tbc-practice-v2-'+cfg.kind;
const read=()=>{try{return JSON.parse(localStorage.getItem(key)||'{"attempts":0,"best":null}')}catch(e){return {attempts:0,best:null}}};
const write=v=>{try{localStorage.setItem(key,JSON.stringify(v))}catch(e){}};
const main=document.querySelector('main')||document.body;
const banner=document.createElement('section');banner.className='tbc-platform';banner.innerHTML='<h2>'+cfg.title+'</h2><p>'+cfg.intro+'</p><div class="tbc-progress-track" role="progressbar" aria-label="تقدم الإجابة" aria-valuemin="0" aria-valuemax="'+cfg.total+'"><div class="tbc-progress-fill"></div></div><div class="tbc-stats"><span>التقدم: <strong class="tbc-done">0</strong> / '+cfg.total+'</span><span>'+((cfg.kind==='speaking'||cfg.kind==='writing')?'آخر مراجعة':'أفضل نتيجة')+': <strong class="tbc-best">—</strong></span><span>عدد المحاولات: <strong class="tbc-attempts">0</strong></span></div><p>تُحفظ النتائج على هذا الجهاز فقط، ولا تُرسل إلى الموقع.</p>';
main.insertBefore(banner,main.firstChild);
const fill=banner.querySelector('.tbc-progress-fill'),doneNode=banner.querySelector('.tbc-done'),bestNode=banner.querySelector('.tbc-best'),attemptNode=banner.querySelector('.tbc-attempts');
const result=document.createElement('section');result.className='tbc-final';result.hidden=true;result.setAttribute('aria-live','polite');result.innerHTML='<h2>نتيجتك النهائية</h2><div class="tbc-score"></div><p class="tbc-note"></p><p class="tbc-best"></p>';
const existingFooter=main.querySelector('footer')||document.querySelector('footer');if(existingFooter)existingFooter.parentNode.insertBefore(result,existingFooter);else main.appendChild(result);
let completed=false;
function progressCount(){
 if(cfg.kind==='dailyLife')return document.querySelectorAll('.quiz[data-done]').length;
 if(cfg.kind==='inference'||cfg.kind==='completeWords')return document.querySelectorAll('#questions .question[data-done]').length;
 if(cfg.kind==='main')return document.querySelectorAll('.q[data-answered]').length;
 if(cfg.kind==='grammar')return document.querySelectorAll('#quiz .q[data-done]').length;
 if(cfg.kind==='mock')return document.querySelectorAll('#questions .q input:checked').length;
 if(cfg.kind==='listening')return document.querySelectorAll('#qgroup1 input:checked,#qgroup2 input:checked').length;
 if(cfg.kind==='speaking'||cfg.kind==='writing')return document.querySelectorAll('.tbc-review-check:checked').length;
 return 0;
}
function getScore(){
 if(cfg.kind==='inference'||cfg.kind==='completeWords'||cfg.kind==='dailyLife'||cfg.kind==='grammar'||cfg.kind==='main'){
  if(progressCount()!==cfg.total)return null;
  const node=document.getElementById('score');const m=node?.textContent.match(/(?:score|النتيجة)[^\d]*(\d+)\s*\/\s*(\d+)/i);return m?{score:+m[1],total:+m[2]}:null;
 }
 if(cfg.kind==='mock'){const node=document.getElementById('score');const m=node?.textContent.match(/(\d+)\s*\/\s*10/);return m?{score:+m[1],total:10}:null}
 if(cfg.kind==='listening'){
  const a=document.getElementById('result1')?.textContent.match(/(\d+)\s*\/\s*4/),b=document.getElementById('result2')?.textContent.match(/(\d+)\s*\/\s*4/);
  return a&&b?{score:+a[1]+ +b[1],total:8}:null;
 }
 if(cfg.kind==='speaking'||cfg.kind==='writing'){const n=progressCount();return n===cfg.total?{score:n,total:cfg.total}:null}
 return null;
}
function update(){
 const n=progressCount();doneNode.textContent=n;fill.style.width=(n/cfg.total*100)+'%';banner.querySelector('[role=progressbar]').setAttribute('aria-valuenow',n);
 const state=read();bestNode.textContent=state.best?state.best.score+'/'+state.best.total:'لم تُسجّل بعد';attemptNode.textContent=state.attempts;
 if(cfg.kind==='speaking'||cfg.kind==='writing')return;
 const score=getScore();if(score&&score.total===cfg.total&&!completed)finish(score);
}
function finish(score){
 completed=true;const state=read();state.attempts=(state.attempts||0)+1;
 if(!state.best||score.total>state.best.total||score.total===state.best.total&&score.score>state.best.score)state.best=score;
 const isSelfReview=cfg.kind==='speaking'||cfg.kind==='writing';
 const checkedCriteria=[],uncheckedCriteria=[];
 if(isSelfReview)document.querySelectorAll('.tbc-review-check').forEach(input=>{
  const label=input.closest('label');
  const value=(label?.textContent||'').replace(/\s+/g,' ').trim();
  if(value)(input.checked?checkedCriteria:uncheckedCriteria).push(value);
 });
 state.history=Array.isArray(state.history)?state.history:[];
 state.history.unshift({score:Number(score.score)||0,total:Number(score.total)||cfg.total,completedAt:new Date().toISOString(),type:isSelfReview?'self-review':'quiz',checkedCriteria,uncheckedCriteria});
 state.history=state.history.slice(0,30);
 write(state);bestNode.textContent=state.best.score+'/'+state.best.total;attemptNode.textContent=state.attempts;
 const pct=score.score/score.total;
 if(cfg.kind==='speaking'||cfg.kind==='writing'){
  result.querySelector('h2').textContent='اكتملت المراجعة الذاتية';
  result.querySelector('.tbc-score').textContent=score.score+' / '+score.total+' معايير أشرت إلى تحققها';
  result.querySelector('.tbc-note').textContent=cfg.kind==='speaking'?'أشرت إلى تحقق '+score.score+' من '+score.total+' معايير في إجابتك الشفهية. راجع المعايير غير المحددة بوصفها جوانب تحتاج إلى تحسين، ثم سجّل إجابة جديدة. هذا تقييم ذاتي وليس درجة رسمية أو تحليلًا آليًا للنطق.':'أشرت إلى تحقق '+score.score+' من '+score.total+' معايير في إجابتك الكتابية. راجع المعايير غير المحددة، وعدّل مسودتك ثم قيّمها مرة أخرى. هذا تقييم ذاتي وليس تصحيحًا آليًا أو درجة رسمية.';
  result.querySelector('.tbc-best').textContent='عدد جلسات المراجعة المكتملة على هذا الجهاز: '+state.attempts;
 }else{
  let note=pct>=.9?'ممتاز! لديك فهم قوي للمادة. راجع التفسيرات لتثبيت المهارات.':pct>=.7?'أداء جيد جدًا. راجع الأسئلة التي أخطأت فيها، وحدد الدليل الذي يقود إلى الإجابة الصحيحة.':pct>=.5?'بداية جيدة. أعد قراءة النص وراجع الشرح العربي، ثم حاول مرة أخرى.':'لا تقلق؛ التقدم يأتي بالتدريب. راجع المفردات والاستراتيجيات، ثم أعد الاختبار.';
  result.querySelector('.tbc-score').textContent=score.score+' / '+score.total+' ('+Math.round(pct*100)+'٪)';
  result.querySelector('.tbc-note').textContent=note;
  result.querySelector('.tbc-best').textContent='أفضل نتيجة محفوظة على هذا الجهاز: '+state.best.score+' / '+state.best.total+' · عدد المحاولات: '+state.attempts;
 }
 result.hidden=false;result.scrollIntoView({behavior:'smooth',block:'nearest'});
}
function finishSelfReview(){return;}
function addArabicNote(parent,text){if(!parent||parent.querySelector('.tbc-ar-explanation'))return;const d=document.createElement('div');d.className='tbc-ar-explanation';d.textContent=text;parent.appendChild(d)}
function setText(selector,text){const el=document.querySelector(selector);if(el)el.textContent=text}
function translateCommon(){
 const replacements=[
 ['Practice note:','ملاحظة حول التدريب:'],['About the audio:','حول التسجيل الصوتي:'],['Privacy:','الخصوصية:'],['Independent practice, not official TOEFL audio or an official score assessment.','هذا تدريب مستقل، وليس تسجيلًا رسميًا من TOEFL أو تقييمًا رسميًا للدرجة.'],['Your microphone recording is processed in your browser. It is not uploaded to this website or sent to a server. Allow microphone access when your browser asks. Recording requires HTTPS and a browser that supports MediaRecorder.','تتم معالجة تسجيل الميكروفون داخل متصفحك، ولا يُرفع إلى الموقع أو يُرسل إلى خادم. اسمح باستخدام الميكروفون عند طلب المتصفح. يتطلب التسجيل اتصال HTTPS ومتصفحًا يدعم MediaRecorder.'],['This is an original independent learning exercise, not an official TOEFL question, scoring tool or prediction of your test score. Always check ETS for the current test format.','هذا تدريب تعليمي مستقل، وليس سؤالًا رسميًا من TOEFL أو أداة لتقدير الدرجة. راجع موقع ETS لمعرفة أحدث صيغة للاختبار.'],['The recording stops automatically after 45 seconds, or you can stop it earlier.','يتوقف التسجيل تلقائيًا بعد 45 ثانية، ويمكنك إيقافه قبل ذلك.'],['Think about your choice and organize a short response.','فكّر في اختيارك ونظّم إجابة قصيرة.'],['When preparation ends, start recording.','عند انتهاء التحضير، ابدأ التسجيل.'],['Complete the preparation stage first.','أكمل مرحلة التحضير أولًا.'],['Your draft stays in this browser page. Use the counter to monitor your response.','تبقى مسودتك في هذه الصفحة على جهازك. استخدم العدّاد لمتابعة إجابتك.'],['State a clear position and support it with specific reasons or examples.','اذكر موقفًا واضحًا وادعمه بأسباب أو أمثلة محددة.'],['What do you believe? Answer the question directly.','ما رأيك؟ أجب عن السؤال مباشرة.'],['Give one or two reasons and explain them with an example.','اذكر سببًا أو سببين واشرحهما بمثال.'],['Show how your example supports your main position.','وضّح كيف يدعم مثالك موقفك الرئيسي.'],['Aim for one well-developed response rather than trying to use complicated vocabulary.','اكتب إجابة متماسكة ومكتملة بدلًا من محاولة استخدام مفردات معقدة.'],['The timer is a practice aid, not a claim about current official test timing.','المؤقت أداة مساعدة للتدريب، ولا يمثل توقيتًا رسميًا للاختبار.'],['Available voices and sound quality vary by device and browser.','تختلف الأصوات المتاحة وجودة النطق باختلاف الجهاز والمتصفح.'],['Speech is generated by your browser using its built-in English voice.','يُنشأ الصوت بواسطة المتصفح باستخدام صوت اللغة الإنجليزية المدمج فيه.'],['Ready. Press Play conversation to listen.','أنت مستعد. اضغط تشغيل المحادثة للاستماع.'],['Ready. Press Play lecture to listen.','أنت مستعد. اضغط تشغيل المحاضرة للاستماع.'],['Uses your browser’s built-in English speech voice when available.','يستخدم صوت النطق الإنجليزي المتاح في متصفحك إن وُجد.'],['Your draft has been saved in this browser.','تم حفظ المسودة في هذا المتصفح.'],['Your browser could not save this draft. You can download a copy instead.','تعذّر على المتصفح حفظ المسودة. يمكنك تنزيل نسخة منها بدلًا من ذلك.'],['Your draft download has started.','بدأ تنزيل المسودة.'],['Your writing stays in this page and is not submitted to a server.','تظل كتابتك داخل هذه الصفحة ولا تُرسل إلى أي خادم.'],['Aim for one clear position, one strong reason, and a relevant example. Do not try to memorize a complicated script.','احرص على توضيح موقفك وذكر سبب قوي ومثال مناسب. لا تحاول حفظ نص معقد.'],['Listen to your answer and check each point honestly.','استمع إلى إجابتك وقيّم كل معيار بموضوعية.'],['This checklist is for learning, not an official score or automated pronunciation assessment.','هذه القائمة للتعلم والمراجعة الذاتية، وليست درجة رسمية أو تقييمًا آليًا للنطق.'],['Start the test','ابدأ الاختبار'],['Submit','إرسال الإجابات'],['No answer selected','لم يتم اختيار إجابة'],['Playback is not supported in this browser.','هذا المتصفح لا يدعم تشغيل الصوت.'],['Recording… Speak clearly and support your answer.','جارٍ التسجيل… تحدث بوضوح وادعم إجابتك.'],['Microphone access was denied. Allow it in your browser settings and try again.','تم رفض الوصول إلى الميكروفون. اسمح به من إعدادات المتصفح ثم حاول مرة أخرى.'],['Could not access the microphone. Check that it is connected and available.','تعذّر الوصول إلى الميكروفون. تحقق من توصيله ومن أنه متاح للاستخدام.']
 ['Reading Practice: Making Inferences','تدريب القراءة: الاستدلال من السياق'],['Reading Practice: Find the Main Idea','تدريب القراءة: تحديد الفكرة الرئيسية'],['Urban Trees and City Life','الأشجار الحضرية والحياة في المدن'],['TOEFL Grammar Mini Test','اختبار قواعد اللغة الإنجليزية للتوفل'],['TOEFL Listening Practice','تدريب الاستماع في TOEFL'],['TOEFL Reading Practice Set','اختبار قراءة TOEFL التجريبي'],['Prepare. Speak. Review.','استعد. تحدث. راجع أداءك.'],['Build your ideas. Write with clarity.','نظّم أفكارك واكتب بوضوح.'],['Read the passage carefully. Then answer questions about its central point, supporting details and vocabulary in context.','اقرأ النص بعناية، ثم أجب عن أسئلة الفكرة الرئيسية والتفاصيل ومعاني المفردات من السياق.'],['Inference questions ask what the passage suggests—not simply what it states. Choose the answer best supported by the information in the text.','تقيس أسئلة الاستدلال ما يمكن فهمه من النص، لا ما يذكره صراحة فقط. اختر الإجابة التي تدعمها الأدلة.'],['Test five essential grammar areas. Select one answer for each question, then review the explanations.','اختبر خمس مهارات أساسية في القواعد. اختر إجابة واحدة لكل سؤال، ثم راجع التفسيرات.'],['Read one original academic passage and answer 10 questions covering main idea, factual information, inference, vocabulary, reference and author purpose. Start the timer when you are ready.','اقرأ نصًا أكاديميًا أصليًا وأجب عن عشرة أسئلة تشمل الفكرة الرئيسية والمعلومات والاستدلال والمفردات والضمائر وغرض الكاتب. ابدأ المؤقت عندما تكون مستعدًا.'],['Listen to two original recordings: a conversation between a student and a university adviser, followed by a short academic lecture. Answer the questions using what you hear.','استمع إلى تسجيلين أصليين: محادثة بين طالب ومرشد جامعي، تليها محاضرة أكاديمية قصيرة. أجب عن الأسئلة اعتمادًا على ما تسمعه.'],['Try this original independent speaking exercise. You will have 15 seconds to prepare and up to 45 seconds to speak.','جرّب تدريب التحدث هذا. لديك 15 ثانية للتحضير وما يصل إلى 45 ثانية للتحدث.'],['Practise developing a focused academic response. Plan your position, support it with relevant reasons and examples, then review your writing.','تدرّب على كتابة إجابة أكاديمية مركزة. حدّد موقفك وادعمه بأسباب وأمثلة مناسبة، ثم راجع كتابتك.'],['How Wetlands Support Healthy Ecosystems','كيف تدعم الأراضي الرطبة النظم البيئية'],['Part 1 — Campus Conversation','الجزء الأول — محادثة جامعية'],['Part 2 — Academic Mini Lecture','الجزء الثاني — محاضرة أكاديمية قصيرة'],['Listen first, then answer Questions 1–4.','استمع أولًا، ثم أجب عن الأسئلة من 1 إلى 4.'],['Listen, then answer Questions 5–8.','استمع، ثم أجب عن الأسئلة من 5 إلى 8.'],['Your task:','المطلوب:'],['Level:','المستوى:'],['Intermediate','متوسط'],['Questions:','عدد الأسئلة:'],['Suggested time:','الوقت المقترح:'],['5 minutes','5 دقائق'],['Words:','عدد الكلمات:'],['Characters:','عدد الأحرف:'],['Not saved','لم تُحفظ المسودة بعد'],['Unsaved changes','تغييرات غير محفوظة'],['Saved on this device','حُفظت على هذا الجهاز'],['Saved draft restored from this device','تمت استعادة المسودة المحفوظة على هذا الجهاز'],['Clear the writing in this box?','هل تريد مسح النص المكتوب في هذه المساحة؟'],['Your draft has been saved in this browser.','تم حفظ المسودة في هذا المتصفح.'],['The text box is now empty.','أصبحت مساحة الكتابة فارغة.'],['Recording…','جارٍ التسجيل…'],['Recording ready. Listen to it and complete the review checklist.','أصبح التسجيل جاهزًا. استمع إليه ثم أكمل قائمة المراجعة.'],['Preparation complete. You can start recording.','انتهى وقت التحضير. يمكنك بدء التسجيل.'],['Ready when you are.','ابدأ عندما تكون مستعدًا.'],['Playback stopped.','تم إيقاف التشغيل.'],['Playback complete. You can listen again or submit your answers.','اكتمل الاستماع. يمكنك إعادة التشغيل أو إرسال إجاباتك.'],['Start practice timer','ابدأ مؤقت التدريب'],['Start recording','بدء التسجيل'],['Stop recording','إيقاف التسجيل'],['Check Part 1 answers','تحقق من إجابات الجزء الأول'],['Check Part 2 answers','تحقق من إجابات الجزء الثاني'],['Academic discussion prompt','سؤال مناقشة أكاديمية'],['Your practice paragraph','فقرتك التدريبية'],['Your writing response','إجابتك الكتابية'],['I believe that university students should...','أرى أن على طلاب الجامعة...'],['Aim for one focused paragraph. Your writing stays in this page and is not submitted to a server.','اكتب فقرة واحدة واضحة. تظل إجابتك داخل هذه الصفحة ولا تُرسل إلى أي خادم.'],['Listen to your answer and check each point honestly.','استمع إلى إجابتك وقيّم كل معيار بموضوعية.'],['Check each item after reviewing your response.','ضع علامة أمام كل معيار بعد مراجعة إجابتك.'],['Start 15-second preparation','ابدأ التحضير لمدة 15 ثانية'],['Your recording','تسجيلك الصوتي'],['Download my recording','تنزيل تسجيلي الصوتي'],['Download my draft','تنزيل المسودة'],['Save draft on this device','حفظ المسودة على هذا الجهاز'],['Clear draft','مسح المسودة'],['Try again','أعد المحاولة'],['Reset test','إعادة الاختبار'],['Reset','إعادة التعيين'],['Useful vocabulary','مفردات مهمة'],['How to review your answers','كيفية مراجعة إجاباتك'],['Reading strategy','استراتيجية القراءة'],['Review your response','راجع إجابتك'],['Review your writing','راجع كتابتك'],['Plan before you write','خطّط قبل الكتابة'],['Write your response','اكتب إجابتك'],['Record your answer','سجّل إجابتك'],['Preparation time','وقت التحضير'],['Your speaking prompt','موضوع التحدث'],['Correct answer:','الإجابة الصحيحة:'],['Your answer:','إجابتك:'],['Part 1 result:','نتيجة الجزء الأول:'],['Part 2 result:','نتيجة الجزء الثاني:'],['Question ','السؤال '],['Correct','صحيح'],['Incorrect','غير صحيح'],['Best score on this device:','أفضل نتيجة على هذا الجهاز:'],['Best score:','أفضل نتيجة:'],['Not recorded yet','لم تُسجّل بعد'],['Excellent work.','أداء ممتاز.'],['Good effort.','أحسنت المحاولة.'],['Keep practising.','واصل التدريب.']
 ['← TOEFL Practice Center','العودة إلى مركز تدريب TOEFL'],['Back to TOEFL Practice Center','العودة إلى مركز تدريب TOEFL'],['TOEFL Practice Center','مركز تدريب TOEFL'],
 ['Read the passage','اقرأ النص'],['Questions','الأسئلة'],['Useful vocabulary','مفردات مهمة'],['Reading strategy','استراتيجية القراءة'],['How to review your answers','كيف تراجع إجاباتك'],['Try again','أعد المحاولة'],['Reset test','إعادة الاختبار'],['Reset','إعادة التعيين'],['Back to the learning hub','العودة إلى الصفحة الرئيسية'],['Back to study guides','العودة إلى أدلة الدراسة'],['Listen first, then answer','استمع أولًا ثم أجب'],['Your speaking prompt','موضوع التحدث'],['Preparation time','وقت التحضير'],['Record your answer','سجّل إجابتك'],['Review your response','راجع إجابتك'],['Plan before you write','خطّط قبل الكتابة'],['Write your response','اكتب إجابتك'],['Review your writing','راجع كتابتك'],['Useful language','تعبيرات مفيدة'],['Start recording','بدء التسجيل'],['Stop recording','إيقاف التسجيل'],['Start 15-second preparation','ابدأ التحضير لمدة 15 ثانية'],['Check Part 1 answers','تحقق من إجابات الجزء الأول'],['Check Part 2 answers','تحقق من إجابات الجزء الثاني'],['Start the test','ابدأ الاختبار'],['Submit answers','إرسال الإجابات'],['Download my draft','تنزيل المسودة'],['Save draft on this device','حفظ المسودة على هذا الجهاز'],['Clear draft','مسح المسودة'],['Your recording','تسجيلك الصوتي'],['Correct answer:','الإجابة الصحيحة:'],['Correct','صحيح'],['Incorrect','غير صحيح'],['Score:','النتيجة:']
 ];
 const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,{acceptNode:n=>/^(SCRIPT|STYLE|TEXTAREA)$/i.test(n.parentElement?.tagName||'')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});const nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
 nodes.forEach(n=>{let v=n.nodeValue;for(const [a,b] of replacements)if(v.includes(a))v=v.split(a).join(b);n.nodeValue=v});
}
function initMainIdea(){
 const area=[...document.querySelectorAll('.card')].find(x=>x.querySelector('.q')&&x.querySelector('.opt'));if(!area)return;
 const answers=[1,0,1,2,1];
 const why=['الإجابة الصحيحة تلخص الفكرة العامة للقطعة: للأشجار الحضرية فوائد متعددة، لكن نجاح برامج زراعتها يتطلب تخطيطًا مناسبًا.','توضح الفقرة الأولى أن الأشجار تخفف الحرارة بتوفير الظل وإطلاق بخار الماء الذي يبرّد الهواء المحيط.','كلمة intercept تعني يلتقط أو يعترض مؤقتًا؛ فتيجان الأشجار تلتقط جزءًا من مياه الأمطار.','ذكر الأشجار غير الملائمة للظروف المحلية يوضح أهمية اختيار الأنواع المناسبة للبيئة والتربة والمياه.','لم يذكر النص عمر المباني ضمن العوامل التي ينبغي أن يراعيها المخططون؛ بل ذكر المناخ والمياه والتربة واحتياجات السكان.'];
 const heads=[...area.querySelectorAll('.q')];heads.forEach((h,i)=>{let opts=[];for(let n=h.nextElementSibling;n&&!n.classList.contains('q');n=n.nextElementSibling)if(n.classList.contains('opt'))opts.push(n);if(!opts.length)return;const box=document.createElement('div');box.className='tbc-progress-inline';box.textContent='السؤال '+(i+1)+' من '+heads.length+' — اختر إجابة واحدة.';h.insertAdjacentElement('afterend',box);const exp=document.createElement('div');exp.className='tbc-ar-explanation';exp.hidden=true;opts.forEach((b,j)=>{b.onclick=()=>{if(h.dataset.answered)return;h.dataset.answered='1';const ok=j===answers[i];b.classList.add(ok?'good':'bad');if(!ok)opts[answers[i]].classList.add('good');exp.hidden=false;exp.textContent=(ok?'إجابة صحيحة. ':'إجابة غير صحيحة. ')+why[i];opts.forEach(x=>x.disabled=true);h.dataset.correct=ok?'1':'0';document.getElementById('score').textContent='النتيجة: '+heads.filter(x=>x.dataset.correct==='1').length+' / 5';update()}});opts[opts.length-1].insertAdjacentElement('afterend',exp);h.dataset.explanationNode='1'});
 const reset=document.getElementById('reset');if(reset)reset.textContent='إعادة الاختبار';
}
function initInference(){
 const arabic=['تقارن القطعة بين النظرة القديمة للحدائق بوصفها أماكن للترفيه، والنظرة الأحدث التي تبرز وظائفها البيئية أيضًا.','يربط النص بين قلة الأشجار وارتفاع درجات الحرارة، ولذلك تستهدف بعض المشروعات الأحياء الأقل خضرة.','تحتاج الأشجار الصغيرة إلى وقت وعناية قبل أن توفر ظلًا كبيرًا وفوائد بيئية واضحة.','يعرض الكاتب فوائد زراعة الأشجار، لكنه يؤكد أن نجاحها يعتمد على الصيانة واختيار الأنواع المناسبة واحتياجات السكان.','توضح الفقرة الأخيرة أن زراعة الأشجار ليست حلًا فوريًا، وأن نجاح المشروعات يحتاج إلى تخطيط ورعاية طويلة الأمد.'];
 const original=window.answer;if(typeof original==='function')window.answer=function(i,j,b){original(i,j,b);const node=document.getElementById('ex'+i);if(node)addArabicNote(node,arabic[i]);const q=document.querySelectorAll('.question')[i];if(q&&j===window.qs?.[i]?.c)q.dataset.correct='1';update()};
}
function initGrammar(){
 const explanations=['كلمة Each مفردة، ولذلك نستخدم معها الفعل المفرد was، وليس were أو have.','نستخدم who للإشارة إلى الأشخاص، وهنا تعود على العالم scientist.','Although تأتي قبل جملة تحتوي على فاعل وفعل، وتعبّر عن التناقض بين جفاف الطقس ونجاة المحاصيل.','الفاعل results جمع، ولذلك نستخدم الفعل indicate دون s.','كلمة equipment اسم غير معدود يعامل معاملة المفرد، وصيغة المبني للمجهول هنا was installed.'];
 document.querySelectorAll('#quiz .q').forEach((q,i)=>{const ex=q.querySelector('.explain');if(ex)q.dataset.explainAr=ex.dataset.explainAr=explanations[i];const opts=q.querySelectorAll('.opt');opts.forEach(b=>b.addEventListener('click',()=>setTimeout(()=>{if(q.dataset.done){addArabicNote(ex,explanations[i]);q.dataset.answered='1';update()}},0)))});
}
function initMock(){
 const arabic=['تبدأ القطعة بعرض وظائف الأراضي الرطبة، ثم تنتقل إلى التهديدات وسبل الحماية والاستعادة؛ لذلك فهذا الاختيار يلخص النص كله.','توضح الفقرة الثانية أن النباتات والتربة تبطئان حركة المياه وتسمحان بانتشارها والتسرب التدريجي إلى الأرض، مما قد يخفف الفيضانات.','كلمة severity تعني شدة الأمر أو خطورته؛ والمقصود هنا مدى شدة الفيضانات.','تذكر القطعة أن النباتات والرواسب قد تحتجز بعض الملوثات والعناصر الغذائية الزائدة أو تمتصها أو تحولها بعمليات حيوية.','تختلف فاعلية الأراضي الرطبة باختلاف حالتها والمواد الموجودة فيها والظروف المحلية؛ لذلك لا تكون فوائدها متطابقة في كل مكان.','الضمير them يعود على الأراضي الرطبة؛ فالطيور قد تعتمد عليها للحصول على الغذاء والمأوى أثناء الهجرة.','يقارن الكاتب بين النظرة القديمة التي اعتبرت الأراضي الرطبة أراضي غير منتجة، والفهم البيئي الأحدث لقيمتها.','تتطلب الاستعادة فهم ظروف المياه الأصلية والأنواع المحلية والضغوط التي تؤثر في الموقع.','يشير النص صراحة إلى أن حماية الأراضي الرطبة من التلف غالبًا أسهل من إعادة بناء وظائفها البيئية بعد فقدانها.','ينظم الكاتب أفكاره بالانتقال من الوظائف البيئية إلى التهديدات، ثم إلى الحماية والاستعادة والإدارة.'];
 const observer=new MutationObserver(()=>{const items=document.querySelectorAll('#review .review-item');items.forEach((x,i)=>addArabicNote(x,arabic[i]||''));const score=Number(document.getElementById('score')?.textContent.match(/\\d+/)?.[0]||0);const note=document.getElementById('resultText');if(note&&document.getElementById('result')?.style.display==='block')note.textContent=score>=9?'ممتاز! لديك فهم قوي للنص. راجع التفسيرات لتثبيت المهارات.':score>=7?'أداء جيد. راجع الأسئلة التي أخطأت فيها وحدد الدليل في النص.':score>=5?'أنت تطور مهاراتك. أعد قراءة النص وراجع التفسيرات العربية بعناية.':'واصل التدريب. ركّز على تحديد الدليل وفهم نوع السؤال قبل اختيار الإجابة.';});const review=document.getElementById('review');if(review)observer.observe(review,{childList:true,subtree:true});
}
function initListening(){
 const arabic=['يسأل الطالب المرشد عن إمكانية مشاركة طلاب المرحلة الجامعية في مشروع بحثي يدرس جودة المياه في الأنهار المحلية.','تهتم الطالبة بالمشروع لأنه يرتبط بما تدرسه في العلوم البيئية، وخاصة تأثير استخدام الأراضي في الأنهار.','أوضح المرشد أن الخطوة الأولى هي حضور الاجتماع التعريفي الذي سيشرح فيه منسق المشروع المهام والوقت المطلوب.','لدى الطالبة معمل ينتهي الساعة الثانية والنصف، وتحتاج إلى التأكد من مكان الاجتماع ووقت الانتقال قبل تأكيد حضورها.','تتناول المحاضرة كيفية تأثير النباتات المزهرة والملقحات الحيوانية بعضها في بعض.','مثال الأزهار التي تتفتح ليلًا وتطلق روائح واضحة يشرح تكيف النباتات مع الملقحات النشطة في الظلام.','إذا أصبح أحد الملقحات أقل انتشارًا، فقد يقل نجاح تكاثر النبات الذي يعتمد عليه بدرجة كبيرة.','توضح المحاضرة أن الملقحات تحصل على الغذاء والنباتات تستفيد من نقل حبوب اللقاح، لكن التغيرات البيئية قد تعطل هذه العلاقة.'];
 [1,2].forEach(part=>{const btn=document.getElementById('submit'+part);if(btn)btn.addEventListener('click',()=>setTimeout(()=>{const from=part===1?0:4;const box=document.getElementById('result'+part);box.querySelectorAll('.review').forEach((r,i)=>addArabicNote(r,arabic[from+i]));const a=getComputedStyle(document.getElementById('result1')).display!=='none',b=getComputedStyle(document.getElementById('result2')).display!=='none';if(a&&b){const score=[1,2].reduce((sum,p)=>{const m=document.getElementById('result'+p).textContent.match(/(\d+)\s*\/\s*4/);return sum+(m?+m[1]:0)},0);finish({score,total:8})}update()},0))});
}function initSelfReview(){
 const labels=cfg.kind==='speaking'?[
 'أجبت عن السؤال مباشرة ووضحت تفضيلي بوضوح.','قدمت سببًا مناسبًا يدعم اختياري.','أضفت مثالًا محددًا أو تفصيلًا مفيدًا.','رتبت الأفكار ترتيبًا منطقيًا يسهل فهمه.','تحدثت بوضوح وبسرعة طبيعية دون توقفات طويلة.','استخدمت مفردات مناسبة وقواعد صحيحة في معظم الإجابة.'
 ]:[
 'أجبت عن السؤال المحدد وذكرت موقفًا واضحًا.','كان لكل فقرة أو فكرة هدف واضح.','شرحت الأسباب بدلًا من الاكتفاء بسردها.','قدمت أمثلة محددة ومرتبطة بالموضوع.','ربطت الأفكار ببعضها بصورة منطقية.','راجعت القواعد وتصريف الأفعال والإملاء وعلامات الترقيم.','حذفت التكرار والجمل غير الواضحة.'
 ];
 const checks=[...document.querySelectorAll(cfg.kind==='speaking'?'.card input[type=checkbox]':'#reviewList input[type=checkbox]')];
 const target=cfg.kind==='speaking'?checks[0]?.closest('.card'):document.getElementById('reviewList')?.parentElement;
 checks.forEach((c,i)=>{
  c.classList.add('tbc-review-check');
  const label=c.closest('label');
  if(label&&labels[i]){
   const txt=[...label.childNodes].filter(n=>n.nodeType===Node.TEXT_NODE);
   if(txt.length)txt[txt.length-1].nodeValue=' '+labels[i];
  }
 });
 const hint=document.createElement('p');
 hint.className='tbc-ar-note';
 hint.textContent=cfg.kind==='speaking'?'ضع علامة أمام كل معيار تحقق في تسجيلك، واترك المعايير التي تحتاج إلى تحسين دون تحديد. يمكنك حفظ تقييم جزئي. النتيجة مراجعة ذاتية وليست درجة رسمية أو تحليلًا آليًا للنطق.':'ضع علامة أمام كل معيار تحقق في إجابتك، واترك المعايير التي تحتاج إلى تحسين دون تحديد. يمكنك حفظ تقييم جزئي، ثم العودة إلى المسودة وتحسينها.';
 const submit=document.createElement('button');
 submit.type='button';
 submit.className='btn tbc-self-review-save';
 submit.textContent='حفظ نتيجة التقييم الذاتي';
 submit.disabled=true;
 checks.forEach(c=>c.addEventListener('change',()=>{
  const n=progressCount();
  if(cfg.kind==='speaking')setText('.result strong','التقييم الذاتي: '+n+' من '+cfg.total+' معايير مكتملة');
  else setText('#reviewFeedback','أكملت '+n+' من '+cfg.total+' معايير للمراجعة.');
  submit.disabled=n===0||completed;
  update();
 }));
 submit.addEventListener('click',()=>{
  const n=progressCount();
  if(n===0||completed)return;
  finish({score:n,total:cfg.total});
  checks.forEach(c=>c.disabled=true);
  submit.disabled=true;
 });
 if(target){target.insertBefore(hint,target.firstChild);target.appendChild(submit);}
}
function initArabicHints(){
 const hint=document.createElement('p');hint.className='tbc-ar-note';hint.textContent='تنبيه: نصوص الأسئلة والاختيارات باللغة الإنجليزية عمدًا لمحاكاة لغة اختبار TOEFL. اقرأ التعليمات والتفسيرات العربية، ثم حاول فهم السؤال دون ترجمة كل كلمة.';const q=document.querySelector('#questions,#quiz,#qgroup1');if(q)q.parentNode.insertBefore(hint,q);
}
translateCommon();
if(cfg.kind==='inference')initInference();
if(cfg.kind==='main')initMainIdea();
if(cfg.kind==='grammar')initGrammar();
if(cfg.kind==='mock')initMock();
if(cfg.kind==='listening')initListening();
if(cfg.kind==='speaking'||cfg.kind==='writing')initSelfReview();
initArabicHints();
document.addEventListener('change',update);
const mo=new MutationObserver(update);mo.observe(main,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['data-done','data-answered','style']});
document.addEventListener('click',event=>{
 const button=event.target.closest('button');if(!button)return;
 const label=(button.textContent||'').trim().toLowerCase();
 if(['try again','reset test','reset','أعد المحاولة','إعادة الاختبار','إعادة التعيين'].includes(label)){
  completed=false;result.hidden=true;
 }
});
update();
})();