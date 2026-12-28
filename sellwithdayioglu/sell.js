function openMail(){var u=['burak',String.fromCharCode(64),'burakdayioglu','.net'].join('');window.location.href='mail'+'to:'+u;}

(function(){
  var btn=document.getElementById('copy-email'),text=document.getElementById('email-text');
  if(!btn||!text)return;
  var label=btn.dataset;
  function flash(msg){btn.textContent=msg;setTimeout(function(){btn.textContent=label.copy;},2000);}
  function selectText(){
    var range=document.createRange();range.selectNodeContents(text);
    var sel=window.getSelection();sel.removeAllRanges();sel.addRange(range);
    flash(label.manual);
  }
  btn.addEventListener('click',function(){
    if(navigator.clipboard&&window.isSecureContext){
      navigator.clipboard.writeText(text.textContent).then(function(){flash(label.copied);},selectText);
    }else{selectText();}
  });
})();
