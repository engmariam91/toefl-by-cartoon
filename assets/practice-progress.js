(()=>{'use strict';
const prefix='tbc-practice-v2-';
const tests=[
 {kind:'inference',title:'القراءة: الاستدلال',skill:'reading',type:'quiz',href:'/practice/reading-inference',description:'استنتاج المعنى الذي تدعمه الأدلة في النص.'},
 {kind:'main',title:'القراءة: الفكرة الرئيسية',skill:'reading',type:'quiz',href:'/practice/reading-main-idea',description:'تحديد الفكرة الرئيسية والتفاصيل ومعاني المفردات.'},
 {kind:'completeWords',title:'القراءة: Complete the Words',skill:'reading',type:'quiz',href:'/practice/toefl-complete-the-words',description:'استكمال الحروف الناقصة وفهم المفردات في سياق النص وفق صيغة TOEFL الحالية.'},
 {kind:'dailyLife',title:'القراءة: Read in Daily Life',skill:'reading',type:'quiz',href:'/practice/toefl-read-daily-life',description:'قراءة الإعلانات والرسائل والجداول اليومية والإجابة عن أسئلة الفكرة والتفاصيل والاستدلال.'},
 {kind:'grammar',title:'قواعد اللغة الإنجليزية',skill:'grammar',type:'quiz',href:'/practice/toefl-grammar-mini-test',description:'تطبيق قواعد مهمة في سياق أسئلة TOEFL.'},
 {kind:'listening',title:'الاستماع في TOEFL',skill:'listening',type:'quiz',href:'/practice/toefl-listening-practice',description:'فهم محادثة جامعية ومحاضرة أكاديمية.'},
 {kind:'mock',title:'اختبار القراءة التجريبي',skill:'reading',type:'quiz',href:'/practice/toefl-reading-mock-test',description:'اختبار قراءة أكاديمية شامل من عشرة أسئلة.'},
 {kind:'speaking',title:'التحدث: مراجعة ذاتية',skill:'speaking',type:'self',href:'/practice/toefl-speaking-practice',description:'راجع إجابتك الشفهية وفق ستة معايير.'},
 {kind:'writing',title:'الكتابة: مراجعة ذاتية',skill:'writing',type:'self',href:'/practice/toefl-writing-practice',description:'راجع إجابتك الكتابية وفق سبعة معايير.'}
];
const skillNames={reading:'القراءة',listening:'الاستماع',grammar:'القواعد',speaking:'التحدث',writing:'الكتابة'};
const skillLinks={reading:'/practice/toefl-read-daily-life',listening:'/practice/toefl-listening-practice',grammar:'/practice/toefl-grammar-mini-test',speaking:'/practice/toefl-speaking-practice',writing:'/practice/toefl-writing-practice'};
function read(test){try{const value=JSON.parse(localStorage.getItem(prefix+test.kind)||'{}');return{attempts:Number(value.attempts)||0,best:value.best||null,history:Array.isArray(value.history)?value.history:[]}}catch(e){return{attempts:0,best:null,history:[]}}}
function escapeHTML(value){return String(value??'').replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]))}
function percent(score,total){return total>0?Math.round(score/total*100):0}
function dateText(value){if(!value)return'لا يتوفر تاريخ سابق';const date=new Date(value);if(Number.isNaN(date.getTime()))return'تاريخ غير متاح';return new Intl.DateTimeFormat('ar-EG',{dateStyle:'medium'}).format(date)}
const data=tests.map(test=>({...test,...read(test)}));
function latest(test){return test.history[0]||null}
function currentResult(test){const entry=latest(test);if(entry)return{score:Number(entry.score)||0,total:Number(entry.total)||test.best?.total||1,date:entry.completedAt||null,legacy:false,entry};if(test.best)return{score:Number(test.best.score)||0,total:Number(test.best.total)||1,date:null,legacy:true,entry:null};return null}
function metricText(result,test){if(!result)return'لم يُجرّب بعد';if(test.type==='self')return result.score+' / '+result.total+' معيارًا في آخر مراجعة';return result.score+' / '+result.total+' ('+percent(result.score,result.total)+'٪)'}
function testCard(test){
 const result=currentResult(test),best=test.best,latestEntry=latest(test);
 const a=metricText(result,test);
 const b=best?(test.type==='self'?best.score+' / '+best.total+' معيارًا':best.score+' / '+best.total+' ('+percent(best.score,best.total)+'٪)'):'—';
 let details='';
 if(test.type==='self'&&latestEntry){
  const good=Array.isArray(latestEntry.checkedCriteria)?latestEntry.checkedCriteria:[];
  const work=Array.isArray(latestEntry.uncheckedCriteria)?latestEntry.uncheckedCriteria:[];
  if(good.length)details+='<p><strong>جوانب أشرت إلى تحققها:</strong></p><ul class="detail-list">'+good.slice(0,4).map(x=>'<li>'+escapeHTML(x)+'</li>').join('')+'</ul>';
  if(work.length)details+='<p><strong>جوانب اخترت تحسينها:</strong></p><ul class="detail-list">'+work.slice(0,4).map(x=>'<li>'+escapeHTML(x)+'</li>').join('')+'</ul>';
 }
 const status=test.type==='self'?'<span class="pill self">تقييم ذاتي</span>':'<span class="pill">اختبار موضوعي</span>';
 const progress=result?'<div class="bar"><span style="width:'+percent(result.score,result.total)+'%"></span></div>':'';
 const date=latestEntry?'<p>آخر تحديث: '+dateText(latestEntry.completedAt)+'</p>':(result&&result.legacy?'<p>نتيجة سابقة محفوظة؛ سيبدأ سجل التواريخ بعد المحاولة التالية.</p>':'');
 return '<article class="test-card"><div class="test-top"><h3>'+escapeHTML(test.title)+'</h3>'+status+'</div><p>'+escapeHTML(test.description)+'</p><div class="test-metrics"><div class="test-metric"><span>آخر نتيجة أو مراجعة</span><strong>'+escapeHTML(a)+'</strong></div><div class="test-metric"><span>'+(test.type==='self'?'أفضل مراجعة':'أفضل نتيجة')+'</span><strong>'+escapeHTML(b)+'</strong></div></div>'+progress+'<p>عدد المحاولات: <strong>'+test.attempts+'</strong></p>'+date+details+'<a class="test-link" href="'+test.href+'">افتح التدريب ←</a></article>';
}
function groupResult(skill){
 const group=data.filter(t=>t.skill===skill);
 if(skill==='speaking'||skill==='writing'){
  const test=group[0],entry=latest(test);
  if(!test.attempts&&!test.best)return null;
  return{self:true,score:entry?entry.score:(test.best?.score??0),total:entry?entry.total:(test.best?.total??0),pct:entry?percent(entry.score,entry.total):null,entry,attempts:test.attempts};
 }
 const results=group.map(t=>({test:t,result:currentResult(t)})).filter(x=>x.result);
 if(!results.length)return null;
 const score=results.reduce((s,x)=>s+x.result.score,0),total=results.reduce((s,x)=>s+x.result.total,0);
 return{self:false,score,total,pct:percent(score,total),count:results.length,attempts:group.reduce((s,t)=>s+t.attempts,0)};
}
function skillCard(skill){
 const result=groupResult(skill),name=skillNames[skill];
 if(!result)return '<article class="skill-card"><div class="test-top"><h3>'+name+'</h3><span class="pill">بانتظار أول نتيجة</span></div><p class="helper">أكمل تدريبًا من هذه المهارة لتكوين مؤشر تقدم.</p><a class="test-link" href="'+skillLinks[skill]+'">ابدأ التدريب ←</a></article>';
 if(result.self){
  const pct=result.pct??0,tag=result.entry?(pct>=80?'<span class="pill strong">تقييم ذاتي مرتفع</span>':pct<60?'<span class="pill needs">جوانب للتحسين</span>':'<span class="pill self">مراجعة ذاتية</span>'):'<span class="pill self">بيانات سابقة</span>';
  const recommendation=result.entry&&result.entry.uncheckedCriteria?.length?'<p class="helper">راجع: '+escapeHTML(result.entry.uncheckedCriteria.slice(0,2).join('، '))+'</p>':'<p class="helper">هذه النسبة تعبّر عن المعايير التي قيّمتها لنفسك، وليست قياسًا آليًا لمستوى الأداء.</p>';
  return '<article class="skill-card"><div class="test-top"><h3>'+name+'</h3>'+tag+'</div><div class="metric-line"><span>المعايير التي أشرت إلى تحققها في آخر مراجعة</span><strong>'+result.score+' / '+result.total+'</strong></div><div class="bar"><span style="width:'+pct+'%"></span></div><p class="helper">عدد جلسات المراجعة: '+result.attempts+'. لا تُدمج هذه البيانات مع درجات الاختبارات الموضوعية.</p>'+recommendation+'<a class="test-link" href="'+skillLinks[skill]+'">تابع المراجعة ←</a></article>';
 }
 const tag=result.pct>=80?'<span class="pill strong">نقطة قوة</span>':result.pct<65?'<span class="pill needs">تحتاج إلى تدريب</span>':'<span class="pill">تقدم مستمر</span>';
 return '<article class="skill-card"><div class="test-top"><h3>'+name+'</h3>'+tag+'</div><div class="metric-line"><span>النتيجة المجمّعة لأحدث المحاولات</span><strong>'+result.score+' / '+result.total+'</strong></div><div class="bar"><span style="width:'+result.pct+'%"></span></div><p class="helper">مؤشر موزون عبر '+result.count+' '+(skill==='reading'?'تدريبات قراءة':'تدريب/تدريبات')+'. عدد المحاولات المسجلة: '+result.attempts+'.</p><a class="test-link" href="'+skillLinks[skill]+'">تابع التدريب ←</a></article>';
}
function skillLists(){
 const objective=['reading','listening','grammar'].map(skill=>({skill,result:groupResult(skill)})).filter(x=>x.result);
 const strong=objective.filter(x=>x.result.pct>=80).sort((a,b)=>b.result.pct-a.result.pct);
 const weak=objective.filter(x=>x.result.pct<65).sort((a,b)=>a.result.pct-b.result.pct);
 document.getElementById('strengths').innerHTML=strong.length?'<ul class="detail-list">'+strong.map(x=>'<li><strong>'+skillNames[x.skill]+'</strong> — '+x.result.pct+'٪ في النتائج الموضوعية.</li>').join('')+'</ul>':'<p class="helper">لا توجد نتيجة موضوعية مرتفعة كافية لتحديد نقطة قوة بعد. واصل إكمال التدريبات.</p>';
 document.getElementById('improvements').innerHTML=weak.length?'<ul class="detail-list">'+weak.map(x=>'<li><strong>'+skillNames[x.skill]+'</strong> — '+x.result.pct+'٪؛ أعد التدريب وراجع التفسيرات العربية.</li>').join('')+'</ul>':'<p class="helper">'+(objective.length?'لم تظهر مهارة دون 65٪ في الاختبارات المسجلة. تابع التدريب لتأكيد هذا المؤشر.':'ستظهر المجالات التي تحتاج إلى تدريب بعد تسجيل نتائج موضوعية.')+'</p>';
 const priority=document.getElementById('nextStep');
 if(weak.length){const x=weak[0];priority.innerHTML='<p>ابدأ بمهارة <strong>'+skillNames[x.skill]+'</strong>؛ فهي الأقل في النتائج الحالية ('+x.result.pct+'٪).</p><a class="test-link" href="'+skillLinks[x.skill]+'">ابدأ التدريب المقترح ←</a>';}
 else if(objective.length){priority.innerHTML='<p>تابع التدريب على المهارة الأقل نسبيًا، وراجع الأخطاء حتى تحافظ على مستوى متوازن.</p>';}
 else{priority.innerHTML='<p>أكمل اختبارًا واحدًا على الأقل. ستحدد اللوحة الأولوية بناءً على النتائج المسجلة.</p>';}
}
function activity(){
 const items=[];
 data.forEach(test=>test.history.forEach(entry=>items.push({test,entry})));
 items.sort((a,b)=>new Date(b.entry.completedAt||0)-new Date(a.entry.completedAt||0));
 const node=document.getElementById('activityList');
 if(!items.length){node.innerHTML='<div class="empty">لم تُسجّل محاولات مؤرخة بعد. افتح أي تدريب وأكمل محاولة أو مراجعة ذاتية.</div>';return;}
 node.innerHTML=items.slice(0,10).map(({test,entry})=>{
  const value=test.type==='self'?entry.score+' / '+entry.total+' معيارًا في المراجعة':entry.score+' / '+entry.total+' ('+percent(entry.score,entry.total)+'٪)';
  return '<article class="activity-item"><div><strong>'+escapeHTML(test.title)+'</strong><small>'+dateText(entry.completedAt)+'</small></div><div>'+escapeHTML(value)+'</div></article>';
 }).join('');
}
function render(){
 const attempted=data.filter(t=>t.attempts>0||t.best);
 const attempts=data.reduce((sum,t)=>sum+t.attempts,0);
 const objective=data.filter(t=>t.type==='quiz').reduce((sum,t)=>sum+t.attempts,0);
 const allHistory=data.flatMap(t=>t.history.map(e=>e.completedAt).filter(Boolean)).sort();
 document.getElementById('completedTests').textContent=attempted.length+' / 9';
 document.getElementById('totalAttempts').textContent=attempts;
 document.getElementById('objectiveAttempts').textContent=objective;
 document.getElementById('lastActivity').textContent=allHistory.length?dateText(allHistory[allHistory.length-1]):'لا يوجد بعد';
 document.getElementById('skillGrid').innerHTML=['reading','listening','grammar','speaking','writing'].map(skillCard).join('');
 skillLists();
 document.getElementById('testGrid').innerHTML=data.map(testCard).join('');
 activity();
}
render();
window.addEventListener('storage',render);
window.addEventListener('pageshow',render);
})();
