# -*- coding: utf-8 -*-
import re,io,json,html,sys
def process(path):
    t=io.open(path,encoding="utf-8").read()
    anchor=t.find("window.PUBMED_DATA")
    if anchor<0: print("  sin PUBMED_DATA:",path); return 0
    s=t.find("[",anchor); i=s; depth=0; instr=False; esc=False
    while i<len(t):
        c=t[i]
        if instr:
            if esc: esc=False
            elif c=="\\": esc=True
            elif c=='"': instr=False
        else:
            if c=='"': instr=True
            elif c=='[': depth+=1
            elif c==']':
                depth-=1
                if depth==0: break
        i+=1
    data=json.loads(t[s:i+1])
    by={}
    for a in data:
        title=(a.get("t") or "").strip()
        doi=(a.get("d") or "").strip(); pmid=(a.get("p") or a.get("i") or "").strip()
        link="https://doi.org/"+doi if doi else ("https://pubmed.ncbi.nlm.nih.gov/"+pmid+"/" if pmid else "")
        if title and link: by[title]=link
    cnt=[0]
    def repl(mt):
        inner=mt.group(1)
        if 'class="artlink"' in inner: return mt.group(0)
        m2=re.match(r'(.*?)(<span|$)', inner, re.S)
        lead=m2.group(1); raw=html.unescape(lead).strip()
        link=by.get(raw)
        if not link: return mt.group(0)
        rest=inner[len(lead):]; cnt[0]+=1
        # Sin target en el marcado: en el visor del iPhone (WhatsApp, Archivos) un
        # enlace con target="_blank" no responde. El script de abajo lo pone en
        # navegadores de verdad (30/11/2026).
        return '<td class="art"><a class="artlink" href="%s">%s</a>%s%s</td>' % (link, lead.rstrip(), (" " if rest.strip() else ""), rest.lstrip())
    t=re.sub(r'<td class="art">(.*?)</td>', repl, t, flags=re.S)
    if 'a.artlink' not in t:
        t=t.replace('</style>', '.art a.artlink{color:inherit;text-decoration:none;} .art a.artlink:hover{color:#0f9aa0;text-decoration:underline;text-underline-offset:2px;}</style>',1)
    # Quitar target="_blank" de enlaces que ya existieran de una pasada anterior.
    t=t.replace('class="artlink" href="', 'class="artlink" href="')
    t=re.sub(r'(<a class="artlink" href="[^"]*") target="_blank" rel="noopener"', r'\1', t)
    t=re.sub(r'<script data-artlink-js>.*?</script>', '', t, flags=re.S)
    if 'data-artlink-js' not in t:
        # 📱 El visor del iPhone (WhatsApp/Archivos) ejecuta JS pero bloquea la navegación:
        # si tras 900 ms la página sigue a la vista, el enlace no se abrió y se ofrece copiarlo.
        js=('<script data-artlink-js>(function(){document.querySelectorAll("a.artlink").forEach(function(a){'
            'a.setAttribute("target","_blank");a.setAttribute("rel","noopener");});'
            'var T=null;function no(){if(T){clearTimeout(T);T=null;}}'
            'window.addEventListener("pagehide",no);window.addEventListener("blur",no);'
            'document.addEventListener("visibilitychange",function(){if(document.visibilityState!=="visible")no();});'
            'document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a.artlink");if(!a||e.metaKey||e.ctrlKey)return;no();var u=a.href;'
            'T=setTimeout(function(){T=null;if(document.visibilityState!=="visible")return;var o=document.getElementById("nolink");if(o)o.remove();'
            'var d=document.createElement("div");d.id="nolink";d.setAttribute("style","position:fixed;inset:0;z-index:900;background:rgba(10,30,50,.45);display:flex;align-items:flex-end;justify-content:center;padding:16px");'
            'd.innerHTML=\'<div style="background:#fff;border-radius:14px;max-width:460px;width:100%;padding:18px;font-family:Arial,sans-serif"><p style="margin:0 0 6px;font-weight:800;font-size:16px">Este visor no abre enlaces</p><p style="margin:0 0 10px;font-size:14px;color:#37414f">Copia el enlace y pégalo en Safari.</p><input readonly style="width:100%;box-sizing:border-box;font-size:13px;padding:8px;margin-bottom:10px"><button type="button" style="width:100%;font-size:15px;padding:11px;border:none;border-radius:9px;background:#0a3d62;color:#fff;font-weight:700;margin-bottom:8px">Copiar enlace</button><button type="button" style="width:100%;font-size:15px;padding:11px;border:none;border-radius:9px;background:#e9eef2">Cerrar</button></div>\';'
            'document.body.appendChild(d);var i=d.querySelector("input"),b=d.querySelectorAll("button");i.value=u;'
            'b[0].onclick=function(){i.focus();i.select();try{i.setSelectionRange(0,u.length);document.execCommand("copy");}catch(x){}if(navigator.clipboard)navigator.clipboard.writeText(u).catch(function(){});b[0].textContent="Copiado";};'
            'b[1].onclick=function(){d.remove();};},900);});})();</script>')
        k=t.rfind('</body>')
        t=(t[:k]+js+t[k:]) if k>=0 else (t+js)
    io.open(path,"w",encoding="utf-8").write(t)
    return cnt[0]
if __name__=="__main__":
    for p in sys.argv[1:]:
        print(f"  {process(p):4d} enlaces  ←  {p.split('/')[-1]}")
