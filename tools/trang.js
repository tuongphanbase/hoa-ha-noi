const o=document.getElementById('ngay'),chu=document.getElementById('ngay-chu'),bang=document.querySelector('.bang');
const ngay=n=>{const d=new Date(2027,0,1+n);return d.getDate()+'/'+(d.getMonth()+1)};
const ve=()=>{const x=+o.value;chu.textContent=ngay(x);o.setAttribute('aria-valuetext','ngày '+ngay(x));
bang.style.setProperty('--x',(x-o.min)/(o.max-o.min)*100+'%');
for(const h of document.querySelectorAll('.hang[data-id]')){const k=SO[h.dataset.id],c=k.n.filter(d=>d<=x&&x<=d+k.k).length;
h.querySelector('strong').textContent=c;h.classList.toggle('co',c*2>=k.n.length)}};
try{const v=localStorage.getItem('hoa-ngay');if(v)o.value=v}catch{}
o.addEventListener('input',()=>{ve();try{localStorage.setItem('hoa-ngay',o.value)}catch{}});ve();
