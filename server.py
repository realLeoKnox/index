#!/usr/bin/env python3
# Index nav: default links embedded + public add-only backend (stdlib only)
# Favicons are fetched server-side and cached in ./icons/, served as /icons/<hash>.<ext>
import json, html, hashlib, time, os, re, sys, socket, ipaddress, threading
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, urljoin
from urllib.request import Request, build_opener, HTTPRedirectHandler
DATA=json.loads(r'''{"title": "Leo's Index", "desc": "网络工具与常用站点，随手添加", "sections": [{"name": "IP & Privacy", "items": [{"title": "IPPure", "url": "https://ippure.com/", "desc": "检测 IP 纯净度、风险与代理特征"}, {"title": "skk.moe", "url": "https://ip.skk.moe/", "desc": "查看当前 IP、归属地与网络信息"}, {"title": "IPIP.LA", "url": "https://ipip.la/", "desc": "查询 IP 归属地、运营商与线路信息"}, {"title": "IP溯源", "url": "https://ip.sy/", "desc": "查询 IP 来源、归属与关联信息"}, {"title": "IPCHECKING", "url": "https://ipcheck.ing/#/", "desc": "检测 IP 类型、风险与匿名程度"}, {"title": "IPJIANCE IP质量检测", "url": "https://ipjiance.com/", "desc": "检测 IP 质量、风险与黑名单情况"}, {"title": "NETDESK IP地址查询", "url": "https://ip.upx8.com/", "desc": "查 IP 归属地、运营商与被墙状态"}, {"title": "IP可用性检查", "url": "https://ip112.cn/", "desc": "检查 IP 是否可用及连通状态"}, {"title": "IPSB", "url": "https://ip.sb/", "desc": "简洁查询当前公网 IP 与归属地"}, {"title": "WebRTC Leak Test", "url": "https://browserleaks.com/webrtc", "desc": "检测 WebRTC 是否泄漏真实 IP"}, {"title": "DNS Leak Test", "url": "https://www.dnsleaktest.com/", "desc": "检测 DNS 请求是否泄漏真实位置"}, {"title": "WHOER", "url": "https://whoer.net/zh", "desc": "综合检测 IP、DNS 与匿名程度"}, {"title": "指纹检测", "url": "https://www.browserscan.net/", "desc": "检测浏览器指纹与设备特征暴露"}, {"title": "IPINFO.IO", "url": "https://ipinfo.io/", "desc": "查询 IP 地理位置、ASN 与运营商"}, {"title": "IPlark", "url": "https://iplark.com/", "desc": "查询 IP 归属、风险与网络画像"}, {"title": "IPINFO.CV", "url": "https://ipinfo.cv/", "desc": "查询 IP 位置、运营商与网络信息"}, {"title": "ip.net.coffee", "url": "https://ip.net.coffee/", "desc": "查看当前 IP 与网络连接信息"}, {"title": "IP大院", "url": "https://ip.ipyard.com/", "desc": "查询 IP 归属地与运营商信息"}, {"title": "微步X社区", "url": "https://x.threatbook.com/", "desc": "微步威胁情报与 IP 信誉查询"}, {"title": "IPLeak", "url": "https://ipleak.net/", "desc": "检测 IP、DNS 与 WebRTC 泄漏"}, {"title": "Cover Your Tracks", "url": "https://coveryourtracks.eff.org/", "desc": "EFF 检测浏览器指纹追踪能力"}, {"title": "AmIUnique", "url": "https://amiunique.org/fingerprint", "desc": "检测浏览器指纹是否足够独特"}, {"title": "Cloudflare ECH 检查", "url": "https://www.cloudflare.com/ssl/encrypted-sni/", "desc": "检测浏览器 ECH/SNI 加密支持"}]}, {"name": "Internet Speedtest", "items": [{"title": "Google Fiber Internet Speed Test", "url": "https://fiber.google.com/speedtest/", "desc": "Google Fiber 官方宽带测速"}, {"title": "Speedtest by Ookla", "url": "https://www.speedtest.net/", "desc": "Ookla 全球节点宽带测速"}, {"title": "Speedtest by Cloudflare", "url": "https://speed.cloudflare.com/", "desc": "Cloudflare 测速与延迟抖动分析"}, {"title": "中科大测速", "url": "https://test.ustc.edu.cn/", "desc": "中国科学技术大学网络测速"}, {"title": "Fast.com", "url": "https://fast.com/", "desc": "Netflix 提供的简洁下载测速"}, {"title": "AT&T Speedtest", "url": "https://www.att.com/support/speedtest/", "desc": "AT&T 官方宽带速度测试"}, {"title": "Verizon Speedtest", "url": "https://www.verizon.com/speedtest/", "desc": "Verizon 官方宽带速度测试"}, {"title": "南京大学测速", "url": "https://test.nju.edu.cn/", "desc": "南京大学校园网测速节点"}, {"title": "南京航空航天大学测速", "url": "http://speed.nuaa.edu.cn/", "desc": "南京航空航天大学测速节点"}, {"title": "齐鲁工业大学测速", "url": "https://speed.qlu.edu.cn/", "desc": "齐鲁工业大学测速节点"}, {"title": "江苏大学测速", "url": "http://speed.ujs.edu.cn/", "desc": "江苏大学校园网测速节点"}, {"title": "台大测速", "url": "http://speed5.ntu.edu.tw/speed5/", "desc": "台湾大学网络测速节点"}, {"title": "台湾政治大学测速", "url": "https://speed.nccu.edu.tw/speedtest/", "desc": "台湾政治大学测速节点"}, {"title": "云南师范大学测速", "url": "https://speedtest.ynnu.edu.cn/", "desc": "云南师范大学测速节点"}, {"title": "宣城职业技术学院测速", "url": "https://speedtest.xcvtc.edu.cn/", "desc": "宣城职业技术学院测速节点"}, {"title": "同济大学测速", "url": "https://dev.tongji.edu.cn/speedtest/", "desc": "同济大学校园网测速节点"}, {"title": "淮南联合大学测速", "url": "http://speed.hnuu.edu.cn/", "desc": "淮南联合大学测速节点"}, {"title": "西安理工大学测速", "url": "https://speedtest.xaut.edu.cn/#/", "desc": "西安理工大学测速节点"}, {"title": "北京邮电大学v6测速", "url": "https://speedtest6.bupt.edu.cn/", "desc": "北京邮电大学 IPv6 测速节点"}, {"title": "openspeedtest", "url": "https://openspeedtest.com/", "desc": "开源网页测速，可自建节点"}, {"title": "Browser Ping", "url": "https://browserping.com/", "desc": "在浏览器里测试网络延迟"}, {"title": "Waveform Bufferbloat", "url": "https://www.waveform.com/tools/bufferbloat", "desc": "测试满载延迟与 Bufferbloat"}, {"title": "M-Lab Speed Test", "url": "https://speed.measurementlab.net/", "desc": "Measurement Lab 开放测速"}, {"title": "TestMy.net", "url": "https://testmy.net/", "desc": "宽带上下行与延迟测速"}]}, {"name": "Network Diagnostics", "items": [{"title": "WhatsMyDNS", "url": "https://www.whatsmydns.net/", "desc": "全球多地查询 DNS 传播情况"}, {"title": "DNSChecker", "url": "https://dnschecker.org/", "desc": "全球节点检测 DNS 解析传播"}, {"title": "SSL Labs", "url": "https://www.ssllabs.com/ssltest/", "desc": "深度检测网站 SSL/TLS 配置"}, {"title": "BGP Hurricane Electric", "url": "https://bgp.he.net/", "desc": "查询 BGP 路由、ASN 与前缀"}, {"title": "bgp.tools", "url": "https://bgp.tools/", "desc": "查询 BGP 路由与 ASN 信息"}, {"title": "ping.pe", "url": "https://ping.pe/", "desc": "全球多节点 Ping 与拨测"}, {"title": "WHO.IS", "url": "https://who.is/", "desc": "查询域名 WHOIS 注册信息"}, {"title": "Cloudflare Radar", "url": "https://radar.cloudflare.com/", "desc": "查看全球网络流量与趋势"}, {"title": "RIPEstat", "url": "https://stat.ripe.net/", "desc": "查询 IP、ASN 与路由数据"}, {"title": "MxToolbox", "url": "https://mxtoolbox.com/", "desc": "诊断 DNS、邮件与黑名单问题"}, {"title": "DNSDumpster", "url": "https://dnsdumpster.com/", "desc": "侦查域名 DNS 记录与子域"}, {"title": "urlscan.io", "url": "https://urlscan.io/", "desc": "扫描 URL 并查看请求与截图"}, {"title": "全球ping", "url": "https://globalping.io", "desc": "全球多节点 Ping、DNS 与 HTTP 拨测"}, {"title": "it dog", "url": "https://www.itdog.cn/", "desc": "国内多地 Ping、测速与拨测工具"}, {"title": "CF优选IP", "url": "https://ip.v2too.top/", "desc": "筛选 Cloudflare 优选 IP"}, {"title": "胡桃CF优选", "url": "https://3666888.xyz/", "desc": "Cloudflare 优选 IP 与域名工具"}, {"title": "Axisnow", "url": "https://www.axisnow.io/zh", "desc": "Leo 的自建边缘平台控制台"}, {"title": "HE tunnel", "url": "https://tunnelbroker.net/", "desc": "Hurricane Electric IPv6 隧道服务"}, {"title": "AWS EC2 Reachability Test", "url": "http://ec2-reachability.amazonaws.com/", "desc": "测试各地到 AWS EC2 的可达性"}, {"title": "crt.sh", "url": "https://crt.sh/", "desc": "查询域名证书透明度日志"}, {"title": "Test IPv6", "url": "https://test-ipv6.com/", "desc": "检测当前网络 IPv6 连接能力"}, {"title": "Google Admin Toolbox", "url": "https://toolbox.googleapps.com/apps/main/", "desc": "Google 网络与邮件诊断工具箱"}, {"title": "Zonemaster", "url": "https://zonemaster.net/en/", "desc": "检测域名 DNS 区域配置质量"}, {"title": "Security Headers", "url": "https://securityheaders.com/", "desc": "检测网站 HTTP 安全响应头"}, {"title": "MDN Observatory", "url": "https://developer.mozilla.org/en-US/observatory", "desc": "Mozilla 网站安全配置扫描"}, {"title": "SSL Checker", "url": "https://www.sslshopper.com/ssl-checker.html", "desc": "检查 SSL 证书安装与到期状态"}]}, {"name": "Dev Tools", "items": [{"title": "JSON Formatter", "url": "https://jsonformatter.org/", "desc": "格式化、校验与查看 JSON"}, {"title": "regex101", "url": "https://regex101.com/", "desc": "在线编写和调试正则表达式"}, {"title": "crontab.guru", "url": "https://crontab.guru/", "desc": "解释和校验 Cron 定时表达式"}, {"title": "File Converter", "url": "https://convertio.co/", "desc": "在线转换文档、图片等文件格式"}, {"title": "时间校对", "url": "https://time.is/", "desc": "查看准确时间并校对设备时钟"}, {"title": "Zstatic CDN Node List", "url": "https://zstaticcdn.com/", "desc": "查看 Zstatic CDN 节点列表"}, {"title": "品牌矢量图获取", "url": "https://worldvectorlogo.com/", "desc": "下载品牌 Logo 矢量图"}, {"title": "VSID-Student ID Generator", "url": "https://idgenerator-xi.vercel.app/", "desc": "生成学生证样式的 ID 图片"}, {"title": "Codex Resets", "url": "https://codex-resets.com/", "desc": "追踪 Codex 用量重置状态"}, {"title": "ONL 模型价格", "url": "https://onlonl.onl/prices", "desc": "对比 AI API 中转站模型价格"}, {"title": "CyberChef", "url": "https://gchq.github.io/CyberChef/", "desc": "编解码、哈希与数据分析工具箱"}, {"title": "IT-Tools", "url": "https://it-tools.tech/", "desc": "开源开发小工具集合"}, {"title": "ExplainShell", "url": "https://explainshell.com/", "desc": "逐项解释 Linux 命令参数"}, {"title": "ShellCheck", "url": "https://www.shellcheck.net/", "desc": "静态检查 Shell 脚本问题"}, {"title": "Composerize", "url": "https://www.composerize.com/", "desc": "把 Docker Run 转成 Compose"}, {"title": "Decomposerize", "url": "https://www.decomposerize.com/", "desc": "把 Compose 转回 Docker Run"}, {"title": "NGINXConfig", "url": "https://nginxconfig.io/", "desc": "生成 Nginx 站点配置"}, {"title": "JWT.io", "url": "https://jwt.io/", "desc": "解析和调试 JWT 令牌"}, {"title": "HTTPBin", "url": "https://httpbin.org/", "desc": "测试 HTTP 请求与响应"}, {"title": "Webhook.site", "url": "https://webhook.site/", "desc": "接收和调试 Webhook 请求"}, {"title": "Mermaid Live", "url": "https://mermaid.live/", "desc": "在线编辑流程图与架构图"}, {"title": "Excalidraw", "url": "https://excalidraw.com/", "desc": "手绘风格白板与架构图"}, {"title": "JarPeek", "url": "https://jarpeek.com/", "desc": "在线 Java 反编译与 JAR 查看"}]}, {"name": "Daily Tools", "items": [{"title": "Mail Test", "url": "https://www.mail-tester.com/", "desc": "检测邮件送达与垃圾邮件评分"}, {"title": "Mail Studio", "url": "https://mail-studio-black.vercel.app/", "desc": "在线编辑和预览邮件模板"}, {"title": "美国电话号码类型查询 Phone Validation", "url": "https://www.phonevalidator.com/index.aspx", "desc": "查询美国号码类型与运营商"}, {"title": "网页时光机", "url": "https://web.archive.org/", "desc": "查看网页历史存档快照"}, {"title": "歌单迁移", "url": "https://music.unmeta.cn/", "desc": "在音乐平台之间迁移歌单"}, {"title": "PC镜像下载", "url": "https://next.itellyou.cn/", "desc": "下载 Windows 等系统镜像"}, {"title": "ns风头像生成", "url": "https://nice-avatar.wwayne.com/", "desc": "生成简约风格头像图片"}, {"title": "Ad Blocker Test", "url": "https://adblock.turtlecute.org/", "desc": "测试广告拦截与 DNS 过滤效果"}, {"title": "Temp Mail", "url": "https://temp-mail.org/", "desc": "生成临时邮箱接收邮件"}, {"title": "Seek.li NS邮箱", "url": "https://seek.li/", "desc": "NodeSeek 用户专属邮箱"}, {"title": "PDF24 Tools", "url": "https://tools.pdf24.org/", "desc": "在线处理、合并与转换 PDF"}, {"title": "Squoosh", "url": "https://squoosh.app/", "desc": "在浏览器本地压缩图片"}, {"title": "哲风壁纸", "url": "https://haowallpaper.com/", "desc": "免费 4K 高清壁纸下载"}, {"title": "PlayZip", "url": "https://playzip.com/", "desc": "PC 游戏免安装下载"}]}, {"name": "Technical Community", "items": [{"title": "V2EX", "url": "https://www.v2ex.com/", "desc": "中文技术与创意工作者社区"}, {"title": "NodeSeek", "url": "https://www.nodeseek.com/", "desc": "中文 VPS 与技术交流社区"}, {"title": "LINUX DO", "url": "https://linux.do/", "desc": "中文开源与 AI 技术社区"}]}, {"name": "NSFW", "items": [{"title": "PornHub", "url": "https://www.pornhub.com", "desc": "成人视频站点"}, {"title": "XXX", "url": "https://xxx.xxx", "desc": "成人内容站点"}, {"title": "AV01", "url": "https://www.av01.tv", "desc": "成人视频站点"}, {"title": "jable", "url": "https://jable.tv", "desc": "成人视频站点"}, {"title": "theporndude", "url": "https://theporndude.com/", "desc": "成人站点导航"}, {"title": "newgrounds", "url": "https://www.newgrounds.com/", "desc": "动画、游戏与创作社区"}, {"title": "derpixon", "url": "https://derpixon.newgrounds.com/", "desc": "Newgrounds 上的创作者页面"}, {"title": "ViciNekoo", "url": "https://www.patreon.com/cw/ViciNekoo", "desc": "Patreon 创作者页面"}]}]}''')
BASE=os.path.dirname(os.path.abspath(__file__))
ADDED=os.path.join(BASE,"added.json")
ICON_DIR=os.path.join(BASE,"icons")
hits={}
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
ICON_EXTS={"png":"image/png","jpg":"image/jpeg","gif":"image/gif","webp":"image/webp","svg":"image/svg+xml","ico":"image/x-icon","bmp":"image/bmp","avif":"image/avif"}

def load_added():
    try: return json.load(open(ADDED,encoding="utf-8"))
    except Exception: return []
def esc(s): return html.escape(str(s or ""),quote=True)
def hue(s): return int(hashlib.md5(str(s).encode()).hexdigest()[:4],16)%360

# ---------- favicon fetching (server-side, cached locally) ----------
def icon_key(url): return hashlib.sha1(str(url).encode()).hexdigest()[:20]
def find_icon(url):
    k=icon_key(url)
    for ext in ICON_EXTS:
        if os.path.isfile(os.path.join(ICON_DIR,f"{k}.{ext}")): return f"{k}.{ext}"
    return None
def host_is_public(host):
    try:
        infos=socket.getaddrinfo(host,None)
    except Exception:
        return False
    for info in infos:
        try:
            if not ipaddress.ip_address(info[4][0]).is_global: return False
        except Exception:
            return False
    return bool(infos)
class SafeRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        p=urlparse(newurl)
        if p.scheme not in ("http","https") or not host_is_public(p.hostname or ""):
            raise ValueError("redirect to non-public host")
        return super().redirect_request(req,fp,code,msg,headers,newurl)
OPENER=build_opener(SafeRedirect)
def fetch_bytes(url,timeout=5,max_bytes=600000):
    p=urlparse(url)
    if p.scheme not in ("http","https") or not host_is_public(p.hostname or ""):
        raise ValueError("non-public host")
    req=Request(url,headers={"User-Agent":UA,"Accept":"text/html,image/*,*/*;q=0.8"})
    with OPENER.open(req,timeout=timeout) as r:
        return r.read(max_bytes+1), (r.headers.get("Content-Type") or "").lower()
def sniff_ext(data,ctype):
    if data[:8]==b"\x89PNG\r\n\x1a\n": return "png"
    if data[:3]==b"\xff\xd8\xff": return "jpg"
    if data[:6] in (b"GIF87a",b"GIF89a"): return "gif"
    if data[:4]==b"RIFF" and data[8:12]==b"WEBP": return "webp"
    if data[:4] in (b"\x00\x00\x01\x00",b"\x00\x00\x02\x00"): return "ico"
    if data[:2]==b"BM": return "bmp"
    if data[4:12] in (b"ftypavif",b"ftypavis"): return "avif"
    head=data[:2000].decode("utf-8","ignore").lower()
    if "<svg" in head: return "svg"
    for ext,mime in ICON_EXTS.items():
        if mime in ctype: return ext
    return None
def icon_candidates(url,timeout=5):
    cands=[]
    try:
        data,_=fetch_bytes(url,timeout=timeout,max_bytes=400000)
        text=data.decode("utf-8","ignore")
        found=[]
        for m in re.finditer(r"<link\b[^>]*>",text,re.I):
            tag=m.group(0)
            rel=re.search(r'rel\s*=\s*["\']([^"\']*)["\']',tag,re.I)
            href=re.search(r'href\s*=\s*["\']([^"\']+)["\']',tag,re.I)
            if not rel or not href: continue
            r=rel.group(1).lower()
            if "icon" not in r: continue
            sizes=re.search(r'sizes\s*=\s*["\'](\d+)',tag,re.I)
            size=int(sizes.group(1)) if sizes else (180 if "apple-touch" in r else 32)
            if href.group(1).startswith("data:"): continue
            found.append((min(size,192),urljoin(url,href.group(1))))
        found.sort(key=lambda x:-x[0])
        cands=[u for _,u in found]
    except Exception:
        pass
    p=urlparse(url); origin=f"{p.scheme}://{p.netloc}"
    defaults=[origin+s for s in ("/favicon.ico","/favicon.png","/apple-touch-icon.png")]
    out=[]
    for u in cands[:4]+defaults+cands[4:]:
        if u not in out: out.append(u)
    return out[:8]
def fetch_icon(url,timeout=5):
    if find_icon(url): return find_icon(url)
    os.makedirs(ICON_DIR,exist_ok=True)
    for cand in icon_candidates(url,timeout=timeout):
        try:
            data,ctype=fetch_bytes(cand,timeout=timeout)
        except Exception:
            continue
        if not data or len(data)>600000: continue
        ext=sniff_ext(data,ctype)
        if not ext: continue
        name=f"{icon_key(url)}.{ext}"; path=os.path.join(ICON_DIR,name)
        tmp=path+".tmp"
        with open(tmp,"wb") as f: f.write(data)
        os.replace(tmp,path)
        return name
    return None
def all_items():
    items=[]
    for s in DATA["sections"]: items.extend(s["items"])
    items.extend(load_added())
    return items
def fetch_all_icons():
    items=all_items()
    def job(it):
        try: return it.get("title",""), fetch_icon(it.get("url",""))
        except Exception: return it.get("title",""), None
    with ThreadPoolExecutor(max_workers=12) as ex:
        results=list(ex.map(job,items))
    got=[r for r in results if r[1]]; miss=[r[0] for r in results if not r[1]]
    print(f"icons {len(got)}/{len(results)}")
    if miss: print("miss:",", ".join(miss))
    return len(got),len(results)

# ---------- rendering ----------
def render():
    secs=[{"name":s["name"],"items":list(s["items"])} for s in DATA["sections"]]
    idx={s["name"]:s for s in secs}
    for a in load_added():
        cat=a.get("section") or "大家添加的"
        if cat not in idx:
            idx[cat]={"name":cat,"items":[]}; secs.append(idx[cat])
        idx[cat]["items"].append(a)
    total=sum(len(s["items"]) for s in secs); parts=[]
    for si,s in enumerate(secs):
        cards=[]
        for it in s["items"]:
            t,u,de=it.get("title",""),it.get("url",""),it.get("desc","")
            icon=find_icon(u)
            if icon:
                badge=f'<span class="badge"><img src="/icons/{icon}" alt="" loading="lazy" onerror="this.parentNode.classList.add(\'letter\');this.parentNode.style.setProperty(\'--h\',\'{hue(t)}\');this.parentNode.textContent=\'{esc((t.strip()[:1] or "?").upper())}\'"></span>'
            else:
                badge=f'<span class="badge letter" style="--h:{hue(t)}">{esc((t.strip()[:1] or "?").upper())}</span>'
            sub=de if de and de!=t else (urlparse(u).hostname or "")
            host=urlparse(u).hostname or ""
            cards.append(f'<div class="card" data-tip="{esc(de or sub)}" data-name="{esc(t)}" data-desc="{esc(de or sub)}" data-url="{esc(u)}" data-host="{esc(host)}" data-cat="{esc(s["name"])}"><a class="card-main" href="{esc(u)}" target="_blank" rel="noopener noreferrer">{badge}<span class="meta"><span class="name">{esc(t)}</span><span class="desc">{esc(sub)}</span></span><span class="arrow">↗</span></a><button class="detail-btn" type="button" aria-expanded="false" aria-label="查看 {esc(t)} 详情" title="详情">⌄</button><div class="detail"><div class="detail-in"><p class="d-desc">{esc(de or sub)}</p><p class="d-meta"><span class="d-cat">{esc(s["name"])}</span><span class="d-host">{esc(host)}</span></p><p class="d-url">{esc(u)}</p><div class="d-actions"><a class="d-open" href="{esc(u)}" target="_blank" rel="noopener noreferrer">打开站点 ↗</a><button class="d-copy" type="button" data-url="{esc(u)}">复制链接</button></div></div></div></div>')
        prev=[]
        for it in s["items"][:8]:
            t2,u2=it.get("title",""),it.get("url",""); ic=find_icon(u2)
            if ic: prev.append(f'<span class="mini"><img src="/icons/{ic}" alt="" loading="lazy" onerror="this.parentNode.classList.add(\'letter\');this.parentNode.style.setProperty(\'--h\',\'{hue(t2)}\');this.parentNode.textContent=\'{esc((t2.strip()[:1] or "?").upper())}\'"></span>')
            else: prev.append(f'<span class="mini letter" style="--h:{hue(t2)}">{esc((t2.strip()[:1] or "?").upper())}</span>')
        parts.append(f'<section class="section reveal" data-name="{esc(s["name"])}" style="--i:{si}"><button class="sec-toggle cat-head" type="button" aria-expanded="false" aria-label="展开或收起 {esc(s["name"])}"><span class="cat-top"><h2><span class="cat-full">{esc(s["name"])}</span><span class="cat-short">{esc({"IP & Privacy":"IP & Privacy","Internet Speedtest":"Speedtest","Network Diagnostics":"Diagnostics","Dev Tools":"Dev Tools","Daily Tools":"Daily Tools","Technical Community":"Tech Community","NSFW":"NSFW"}.get(s["name"],s["name"]))}</span></h2><span class="count">{len(s["items"])} 个链接</span><span class="chev" aria-hidden="true">⌄</span></span><span class="preview">{"".join(prev)}</span></button><div class="grid-wrap"><div class="grid">{"".join(cards)}</div></div></section>')
    cats="".join(f'<option value="{esc(s["name"])}">' for s in secs)
    SHORT={"IP & Privacy":"IP","Internet Speedtest":"Speed","Network Diagnostics":"Diag","Dev Tools":"Dev","Daily Tools":"Daily","Technical Community":"Tech","NSFW":"NSFW"}
    chips="".join(f'<button class="chip" type="button" data-target="{esc(s["name"])}" aria-label="{esc(s["name"])}"><span class="chip-short">{esc(SHORT.get(s["name"],s["name"]))}</span><span class="chip-full">{esc(s["name"])}</span><span class="chip-count">{len(s["items"])}</span></button>' for s in secs)
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#050508"><script>try{{var t=localStorage.getItem('leo-index-theme');if(t==='light'){{document.documentElement.dataset.theme='light';document.querySelector('meta[name="theme-color"]').content='#f4f5fa';}}}}catch(e){{}}</script><meta name="description" content="Leo's Index · 网络工具与常用站点，随手添加"><link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0' stop-color='%2367eaff'/%3E%3Cstop offset='1' stop-color='%23a78bfa'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='64' height='64' rx='14' fill='%23050508'/%3E%3Ccircle cx='32' cy='32' r='13' fill='url(%23g)'/%3E%3C/svg%3E"><title>Leo's Index · 网络工具与常用站点</title><style>
:root{{color-scheme:dark;--bg:#050508;--bg2:#0a0a10;--panel:rgba(10,10,16,.86);--card:rgba(10,10,16,.72);--card-hover:rgba(124,58,237,.06);--text:#f0efe8;--muted:#8e8e9a;--faint:#6b6b78;--border:rgba(255,255,255,.06);--border-hover:rgba(255,255,255,.12);--accent:#00e0ff;--accent2:#7c3aed;--badge-bg:rgba(255,255,255,.96)}}
*{{box-sizing:border-box}}
html,body{{overflow-x:hidden;overflow-x:clip}}
::selection{{background:rgba(124,58,237,.45);color:#fff}}
html{{scrollbar-width:thin;scrollbar-color:rgba(255,255,255,.18) transparent}}
::-webkit-scrollbar{{width:10px}}::-webkit-scrollbar-track{{background:transparent}}
::-webkit-scrollbar-thumb{{background:rgba(255,255,255,.14);border-radius:8px;border:3px solid var(--bg)}}
::-webkit-scrollbar-thumb:hover{{background:rgba(255,255,255,.24)}}
:focus-visible{{outline:2px solid var(--accent);outline-offset:3px;border-radius:8px}}
body{{margin:0;font-feature-settings:"tnum" 0;text-rendering:optimizeLegibility;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","PingFang SC","Microsoft YaHei",system-ui,sans-serif;-webkit-font-smoothing:antialiased;-webkit-tap-highlight-color:transparent}}
#bg{{position:fixed;inset:0;width:100%;height:100%;z-index:0;pointer-events:none}}
body::before{{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;background-image:linear-gradient(rgba(255,255,255,.03) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.03) 1px,transparent 1px);background-size:56px 56px;-webkit-mask-image:radial-gradient(ellipse 90% 55% at 50% 0%,#000 30%,transparent 75%);mask-image:radial-gradient(ellipse 90% 55% at 50% 0%,#000 30%,transparent 75%)}}
.wrap,footer{{position:relative;z-index:1}}
.wrap{{max-width:1120px;margin:0 auto;padding:0 24px}}
header{{padding:42px 0 0;text-align:center}}
.eyebrow{{display:flex;align-items:center;justify-content:center;gap:14px;font-size:12px;font-weight:600;letter-spacing:.32em;text-transform:uppercase;color:var(--accent);margin:0 0 16px;text-indent:.32em}}
.eyebrow::before,.eyebrow::after{{content:"";width:34px;height:1px;background:linear-gradient(90deg,transparent,rgba(0,224,255,.55))}}
.eyebrow::after{{background:linear-gradient(90deg,rgba(167,139,250,.55),transparent)}}
.stats{{display:flex;align-items:center;justify-content:center;gap:12px;margin:12px 0 0;color:var(--faint);font-size:12.5px;letter-spacing:.06em}}
.stats i{{width:3px;height:3px;border-radius:50%;background:rgba(255,255,255,.25)}}
h1{{margin:0;font-size:clamp(28px,4.5vw,40px);font-weight:800;letter-spacing:-.03em;background:linear-gradient(90deg,#f0efe8 0%,#67eaff 55%,#a78bfa 100%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:transparent}}
.sub{{color:var(--muted);margin:12px 0 4px;font-size:15px}}
button{{font:inherit;min-height:44px;padding:10px 20px;border-radius:999px;border:1px solid var(--border);background:transparent;color:var(--muted);cursor:pointer;transition:all .2s;-webkit-tap-highlight-color:transparent;touch-action:manipulation}}
button:hover{{color:var(--text);border-color:var(--border-hover);background:var(--card-hover)}}
button.primary{{background:var(--text);color:#050508;border-color:var(--text);font-weight:600}}
button.primary:hover{{background:#fff;color:#050508}}
#addBtn{{position:fixed;right:22px;bottom:22px;z-index:40;width:52px;height:52px;min-height:52px;padding:0;border-radius:50%;font-size:26px;line-height:1;color:var(--text);background:var(--panel);border:1px solid var(--border-hover);box-shadow:0 10px 30px rgba(0,0,0,.5);backdrop-filter:blur(8px)}}
#addBtn{{transition:transform .25s cubic-bezier(.16,1,.3,1),border-color .2s,color .2s,box-shadow .2s}}
#addBtn:hover{{border-color:var(--accent);color:var(--accent);box-shadow:0 12px 34px rgba(0,224,255,.14)}}
#addBtn:active{{transform:scale(.94)}}
#addBtn[aria-expanded="true"]{{transform:rotate(45deg);border-color:var(--accent);color:var(--accent)}}
@keyframes panelIn{{from{{opacity:0;transform:translateY(10px) scale(.98)}}to{{opacity:1;transform:none}}}}
#addPanel{{animation:panelIn .28s cubic-bezier(.16,1,.3,1);transform-origin:bottom right;position:fixed;right:22px;bottom:86px;z-index:40;width:min(340px,calc(100vw - 32px));padding:18px;border:1px solid var(--border-hover);border-radius:18px;background:var(--panel);box-shadow:0 18px 50px rgba(0,0,0,.55);backdrop-filter:blur(12px)}}
#addPanel[hidden]{{display:none}}
#addPanel h3{{margin:0 0 14px;font-size:15px;font-weight:700}}
#addForm{{display:flex;flex-direction:column;gap:10px}}
#addForm input{{font:inherit;font-size:16px;min-width:0;min-height:48px;padding:12px 16px;border-radius:12px;border:1px solid var(--border);background:var(--panel);color:var(--text);outline:none}}
#addForm input::placeholder{{color:var(--faint)}}
#addForm input:focus{{border-color:rgba(0,224,255,.65);box-shadow:0 0 0 3px rgba(0,224,255,.12)}}
#addForm button:active{{transform:scale(.98)}}
#addForm .row{{display:flex;gap:10px}}
#addForm .row button{{flex:1}}
#msg{{color:var(--muted);min-height:20px;font-size:14px;margin:10px 0 0}}
.chips{{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:22px auto 2px;max-width:860px}}
.chip{{min-height:36px;padding:7px 14px;font-size:13px;display:inline-flex;align-items:center;gap:7px;background:rgba(255,255,255,.025)}}
.chip span{{font-size:11px;font-variant-numeric:tabular-nums;color:var(--faint)}}
.chip:hover{{border-color:rgba(0,224,255,.45);color:var(--text)}}
.chip-all{{color:var(--accent);border-style:dashed}}
main{{padding:8px 0 24px}}
.section{{margin-top:26px;scroll-margin-top:8px}}
.sec-toggle{{display:flex;align-items:center;gap:12px;min-height:44px;padding:4px 2px;border:0;background:none;text-align:left}}
.sec-toggle:hover{{background:none;border-color:transparent}}
.chev{{color:var(--faint);font-size:18px;line-height:1;transition:transform .35s cubic-bezier(.16,1,.3,1),color .2s}}
.sec-toggle:hover .chev{{color:var(--accent)}}
.section.collapsed .chev{{transform:rotate(-90deg)}}
.grid-wrap{{display:grid;grid-template-rows:1fr;opacity:1;transition:grid-template-rows .45s cubic-bezier(.16,1,.3,1),opacity .35s ease}}
.grid-wrap>.grid{{overflow:hidden;min-height:0}}
.section.collapsed .grid-wrap{{grid-template-rows:0fr;opacity:0}}
.sec-head{{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:12px;margin-bottom:12px;padding:10px 2px 8px;background:linear-gradient(180deg,rgba(5,5,8,.88) 55%,rgba(5,5,8,0));backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px)}}
.sec-head h2{{margin:0;font-size:17px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;background:linear-gradient(135deg,#67eaff,#a78bfa);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:transparent;filter:drop-shadow(0 2px 14px rgba(0,224,255,.22))}}
.count{{font-size:11px;font-variant-numeric:tabular-nums;color:var(--muted);background:rgba(255,255,255,.04);border:1px solid var(--border);border-radius:999px;padding:2px 9px}}
.rule{{flex:1;height:1px;background:linear-gradient(90deg,rgba(0,224,255,.35),rgba(124,58,237,.35),rgba(255,255,255,.05))}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));gap:16px;padding:2px}}
.card{{display:flex;align-items:center;gap:14px;padding:17px 16px;border:1px solid var(--border);border-radius:16px;background:linear-gradient(180deg,rgba(255,255,255,.024),rgba(255,255,255,.008)),var(--card);color:inherit;text-decoration:none;transition:transform .22s cubic-bezier(.16,1,.3,1),background .22s ease,border-color .22s ease,box-shadow .22s ease;box-shadow:0 2px 10px rgba(0,0,0,.18)}}
.card:hover{{transform:translateY(-3px);background:var(--card-hover);border-color:rgba(167,139,250,.32);box-shadow:0 14px 34px rgba(0,0,0,.38),0 0 0 1px rgba(124,58,237,.08),0 8px 28px rgba(124,58,237,.12)}}
.card:active{{transform:translateY(-1px) scale(.99)}}
.badge{{flex:0 0 44px;width:44px;height:44px;border-radius:13px;background:var(--badge-bg);display:grid;place-items:center;overflow:hidden;box-shadow:inset 0 0 0 1px rgba(0,0,0,.07),0 5px 16px rgba(0,0,0,.28);transition:transform .22s cubic-bezier(.16,1,.3,1)}}
.card:hover .badge{{transform:scale(1.05)}}
.badge img{{width:26px;height:26px;object-fit:contain;display:block}}
.badge.letter{{background:linear-gradient(135deg,hsl(var(--h) 42% 38%),hsl(calc(var(--h) + 36) 42% 26%));color:#fff;font-weight:700;font-size:18px;text-shadow:0 1px 6px rgba(0,0,0,.35)}}
.meta{{min-width:0;flex:1;display:flex;flex-direction:column;gap:2px}}
.name{{font-weight:600;font-size:15px;letter-spacing:.01em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.desc{{display:none}}
.arrow{{color:var(--accent);font-size:13px;opacity:0;transform:translate(-3px,3px);transition:opacity .2s,transform .2s cubic-bezier(.16,1,.3,1)}}
.card:hover .arrow{{opacity:.9;transform:none}}
.card{{-webkit-touch-callout:none;-webkit-user-select:none;user-select:none}}
#tip{{position:fixed;z-index:60;max-width:min(260px,calc(100vw - 16px));padding:9px 12px;border:1px solid rgba(255,255,255,.08);border-radius:12px;background:rgba(10,10,16,.94);color:var(--text);font-size:13px;line-height:1.5;box-shadow:0 14px 36px rgba(0,0,0,.55);backdrop-filter:blur(10px);pointer-events:none;opacity:0;transform:translateY(4px) scale(.98);transition:opacity .16s ease,transform .16s ease}}
#tip.show{{opacity:1;transform:none}}
#tip .tip-name{{display:block;font-weight:700;font-size:13.5px;margin-bottom:2px;background:linear-gradient(90deg,#67eaff,#a78bfa);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:transparent}}
#tip .tip-desc{{display:block;color:var(--muted)}}
@media (prefers-reduced-motion: reduce){{#tip{{transition:none;transform:none}}}}
#msg.ok{{color:var(--accent)}}#msg.err{{color:#f43f5e}}
footer{{text-align:center;color:var(--faint);font-size:13px;padding:40px 24px 48px;border-top:1px solid var(--border);margin-top:56px}}
@media(max-width:760px){{.grid{{grid-template-columns:1fr 1fr}}}}
@media(max-width:560px){{
.wrap{{padding:0 16px}}
header{{padding:28px 0 0}}
.eyebrow{{margin-bottom:10px}}
h1{{font-size:26px;line-height:1.25}}
.sub{{margin:8px 0 2px;font-size:14px}}
main{{padding-top:8px}}
.section{{margin-top:18px}}
.sec-head{{margin-bottom:10px;gap:10px;padding:10px 2px 8px}}
.sec-head h2{{font-size:15px;letter-spacing:.1em;overflow-wrap:anywhere}}
.grid{{grid-template-columns:repeat(3,1fr);gap:10px}}
.chips{{flex-wrap:nowrap;justify-content:flex-start;overflow-x:auto;padding:2px 2px 8px;margin-top:16px;scrollbar-width:none;-webkit-overflow-scrolling:touch}}
.chips::-webkit-scrollbar{{display:none}}
.chip{{flex:0 0 auto}}
.card{{flex-direction:column;align-items:center;justify-content:flex-start;text-align:center;padding:14px 6px 12px;gap:9px;border-radius:16px;min-height:108px}}
.card:active{{background:var(--card-hover);border-color:rgba(167,139,250,.32);transform:scale(.97)}}
.card:hover{{transform:none}}
.badge{{flex-basis:44px;width:44px;height:44px;border-radius:13px}}
.badge img{{width:26px;height:26px}}
.badge.letter{{font-size:19px}}
.meta{{flex:none;width:100%;align-items:center}}
.name{{font-size:12.5px;line-height:1.35;font-weight:600;white-space:normal;overflow:hidden;text-overflow:clip;overflow-wrap:anywhere;word-break:break-word;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}}
.desc{{display:none}}
.arrow{{display:none}}
#addBtn{{right:16px;bottom:calc(16px + env(safe-area-inset-bottom))}}
#addPanel{{right:16px;bottom:calc(80px + env(safe-area-inset-bottom))}}
.stats{{margin-top:12px;font-size:12px}}
footer{{margin-top:40px;padding:28px 16px calc(28px + env(safe-area-inset-bottom))}}
}}

#dots{{position:fixed;inset:0;width:100%;height:100%;z-index:0;pointer-events:none}}
.grain{{position:fixed;inset:0;z-index:2;pointer-events:none;opacity:.026;mix-blend-mode:overlay;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.95' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}}
#splash{{position:fixed;inset:0;z-index:50;background:#050508;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px;transition:opacity .45s cubic-bezier(.16,1,.3,1),transform .45s cubic-bezier(.16,1,.3,1),visibility .45s}}
#splash.done{{opacity:0;visibility:hidden;pointer-events:none;transform:translateY(-28px)}}
#splash .s-eyebrow{{font-size:11px;letter-spacing:.42em;text-transform:uppercase;color:#6b6b78;margin:0}}
#splash .s-count{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:clamp(64px,14vw,118px);font-weight:700;line-height:1;letter-spacing:-.04em;color:#f0efe8;font-variant-numeric:tabular-nums}}
#splash .s-count small{{font-size:.32em;color:#00e0ff;letter-spacing:0}}
#splash .s-bar{{width:210px;height:2px;border-radius:2px;background:rgba(255,255,255,.12);overflow:hidden}}
#splash .s-fill{{height:100%;width:0;border-radius:2px;background:linear-gradient(90deg,#00e0ff,#7c3aed)}}
@keyframes rise{{from{{opacity:0;transform:translateY(22px)}}to{{opacity:1;transform:none}}}}
header>*{{animation:rise .65s cubic-bezier(.16,1,.3,1) both}}
header>*:nth-child(1){{animation-delay:.58s}}header>*:nth-child(2){{animation-delay:.66s}}
header>*:nth-child(3){{animation-delay:.74s}}header>*:nth-child(4){{animation-delay:.82s}}
.section{{animation:rise .7s cubic-bezier(.16,1,.3,1) both}}
.grid .card{{animation:rise .55s cubic-bezier(.16,1,.3,1) backwards;animation-delay:.95s}}
.grid .card:nth-child(2){{animation-delay:.99s}}.grid .card:nth-child(3){{animation-delay:1.03s}}
.grid .card:nth-child(4){{animation-delay:1.07s}}.grid .card:nth-child(5){{animation-delay:1.11s}}
.grid .card:nth-child(6){{animation-delay:1.15s}}.grid .card:nth-child(7){{animation-delay:1.19s}}
.grid .card:nth-child(8){{animation-delay:1.23s}}.grid .card:nth-child(n+9){{animation-delay:1.27s}}
.section:nth-of-type(1){{animation-delay:.92s}}.section:nth-of-type(2){{animation-delay:1s}}
.section:nth-of-type(3){{animation-delay:1.08s}}.section:nth-of-type(4){{animation-delay:1.16s}}
.section:nth-of-type(5){{animation-delay:1.24s}}.section:nth-of-type(6){{animation-delay:1.32s}}
@media (prefers-reduced-motion: reduce){{
#splash{{display:none}}
header>*,.section,.grid .card,#addPanel{{animation:none}}
.card,#addBtn,.arrow,.badge,.grid-wrap,.chev{{transition:none}}
}}

main{{display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:start;padding-top:26px}}
.section{{margin-top:0;border:1px solid var(--border);border-radius:22px;background:linear-gradient(160deg,rgba(255,255,255,.035),rgba(255,255,255,.008) 55%),rgba(10,10,16,.66);backdrop-filter:blur(10px);box-shadow:0 10px 34px rgba(0,0,0,.32);overflow:hidden;position:relative;transition:border-color .3s,box-shadow .3s,transform .35s cubic-bezier(.16,1,.3,1)}}
.section::before{{content:"";position:absolute;inset:0;pointer-events:none;opacity:0;transition:opacity .35s;background:radial-gradient(420px circle at var(--mx,50%) var(--my,50%),rgba(124,58,237,.16),rgba(0,224,255,.05) 45%,transparent 70%)}}
.section:hover{{border-color:rgba(167,139,250,.35);box-shadow:0 18px 44px rgba(0,0,0,.42),0 10px 36px rgba(124,58,237,.14)}}
.section:hover::before{{opacity:1}}
.section:not(.collapsed){{grid-column:1/-1;border-color:rgba(0,224,255,.28)}}
.cat-head{{display:flex;flex-direction:column;align-items:stretch;gap:16px;width:100%;min-height:0;padding:22px 22px 20px;border:0;background:none;text-align:left;position:relative;z-index:1}}
.cat-head:hover{{background:none}}
.cat-top{{display:flex;align-items:center;gap:12px}}
.cat-top h2{{margin:0;font-size:19px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;background:linear-gradient(135deg,#67eaff,#a78bfa);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:transparent;filter:drop-shadow(0 2px 14px rgba(0,224,255,.22))}}
.cat-top .count{{margin-left:auto}}
.cat-top .chev{{font-size:20px}}
.preview{{display:flex;align-items:center}}
.mini{{flex:0 0 34px;width:34px;height:34px;margin-right:-7px;border-radius:10px;background:var(--badge-bg);display:grid;place-items:center;overflow:hidden;box-shadow:inset 0 0 0 1px rgba(0,0,0,.08),0 4px 12px rgba(0,0,0,.35);transition:transform .25s cubic-bezier(.16,1,.3,1)}}
.section:hover .mini{{transform:translateY(-2px)}}
.mini img{{width:20px;height:20px;object-fit:contain;display:block}}
.mini.letter{{background:linear-gradient(135deg,hsl(var(--h) 42% 38%),hsl(calc(var(--h) + 36) 42% 26%));color:#fff;font-weight:700;font-size:14px}}
.section .grid-wrap{{position:relative;z-index:1}}
.section .grid{{padding:4px 18px 20px}}
.reveal{{opacity:0;transform:translateY(34px) scale(.985)}}
.reveal.in{{opacity:1;transform:none;transition:opacity .7s cubic-bezier(.16,1,.3,1),transform .7s cubic-bezier(.16,1,.3,1),border-color .3s,box-shadow .3s;transition-delay:calc(var(--i,0)*70ms),calc(var(--i,0)*70ms),0s,0s}}
#bg{{transform:scale(1.06);will-change:transform}}
@media(max-width:760px){{main{{grid-template-columns:1fr;gap:14px;padding-top:20px}}.cat-head{{padding:18px 18px 16px}}.cat-top h2{{font-size:16px}}.section .grid{{padding:2px 12px 16px}}}}
@media (prefers-reduced-motion: reduce){{.reveal{{opacity:1;transform:none;transition:none}}.section,.mini{{transition:none}}}}

.card{{position:relative;padding:0;flex-direction:column;align-items:stretch;gap:0}}
.card-main{{display:flex;align-items:center;gap:14px;padding:17px 44px 17px 16px;color:inherit;text-decoration:none;border-radius:16px}}
.card.expanded{{grid-column:span 2;border-color:rgba(0,224,255,.35);box-shadow:0 16px 38px rgba(0,0,0,.4),0 8px 28px rgba(124,58,237,.14)}}
.detail-btn{{position:absolute;right:10px;bottom:10px;width:30px;height:30px;min-height:30px;padding:0;border-radius:50%;display:grid;place-items:center;font-size:15px;line-height:1;color:var(--muted);background:rgba(255,255,255,.04);z-index:2;transition:transform .35s cubic-bezier(.16,1,.3,1),color .2s,border-color .2s,background .2s}}
.detail-btn:hover{{color:var(--accent);border-color:rgba(0,224,255,.5);background:rgba(0,224,255,.07)}}
.card.expanded .detail-btn{{transform:rotate(180deg);color:var(--accent)}}
.detail{{display:grid;grid-template-rows:0fr;opacity:0;transition:grid-template-rows .45s cubic-bezier(.16,1,.3,1),opacity .35s ease}}
.detail-in{{overflow:hidden;min-height:0;padding:0 18px}}
.card.expanded .detail{{grid-template-rows:1fr;opacity:1}}
.card.expanded .detail-in{{padding:2px 18px 18px}}
.d-desc{{margin:0 0 10px;font-size:14px;line-height:1.65;color:var(--text)}}
.d-meta{{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 8px;font-size:12px}}
.d-cat{{color:var(--accent);border:1px solid rgba(0,224,255,.35);border-radius:999px;padding:2px 10px}}
.d-host{{color:var(--muted);border:1px solid var(--border);border-radius:999px;padding:2px 10px}}
.d-url{{margin:0 0 14px;font-size:12.5px;color:var(--faint);word-break:break-all;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.d-actions{{display:flex;gap:10px;flex-wrap:wrap}}
.d-open{{display:inline-flex;align-items:center;min-height:40px;padding:9px 18px;border-radius:999px;text-decoration:none;font-size:14px;font-weight:600;color:#04121a;background:linear-gradient(90deg,#67eaff,#a78bfa);transition:transform .2s,box-shadow .2s}}
.d-open:hover{{transform:translateY(-1px);box-shadow:0 8px 22px rgba(0,224,255,.25)}}
.d-copy{{min-height:40px;padding:9px 18px;font-size:14px}}
@media(max-width:560px){{
.card{{padding:0;min-height:0}}
.card-main{{flex-direction:column;align-items:center;text-align:center;padding:14px 6px 26px;gap:9px;min-height:108px}}
.card.expanded{{grid-column:1/-1}}
.card.expanded .card-main{{flex-direction:row;text-align:left;padding:16px 48px 6px 16px;min-height:0}}
.card.expanded .meta{{align-items:flex-start}}
.card.expanded .name{{-webkit-line-clamp:unset;font-size:15px}}
.detail-btn{{right:6px;bottom:6px;width:26px;height:26px;min-height:26px;font-size:13px}}
.card.expanded .detail-in{{padding:4px 16px 16px}}
}}
@media (prefers-reduced-motion: reduce){{.detail,.detail-btn,.d-open{{transition:none}}}}

/* theme toggle */
#themeBtn{{position:fixed;top:16px;right:16px;z-index:40;width:44px;height:44px;min-height:44px;padding:0;border-radius:50%;display:grid;place-items:center;color:var(--muted);background:var(--panel);border:1px solid var(--border-hover);box-shadow:0 8px 24px rgba(0,0,0,.35);backdrop-filter:blur(8px);transition:color .2s,border-color .2s,transform .2s}}
#themeBtn:hover{{color:var(--accent);border-color:var(--accent)}}
#themeBtn:active{{transform:scale(.94)}}
#themeBtn svg{{width:20px;height:20px;display:block}}
#themeBtn .ico-moon{{display:none}}
html[data-theme="light"] #themeBtn .ico-sun{{display:none}}
html[data-theme="light"] #themeBtn .ico-moon{{display:block}}
@media(max-width:560px){{#themeBtn{{top:calc(12px + env(safe-area-inset-top));right:12px}}}}
@media (prefers-reduced-motion: reduce){{#themeBtn{{transition:none}}}}
/* light theme */
html[data-theme="light"]{{--bg:#f4f5fa;--bg2:#eceef6;--panel:rgba(255,255,255,.92);--card:rgba(255,255,255,.78);--card-hover:rgba(124,58,237,.07);--text:#171722;--muted:#4c4c5c;--faint:#65657a;--border:rgba(20,20,40,.09);--border-hover:rgba(20,20,40,.2);--accent:#0e7490;--accent2:#7c3aed;--badge-bg:#fff;color-scheme:light}}
html[data-theme="light"] body::before{{background-image:linear-gradient(rgba(20,20,60,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(20,20,60,.05) 1px,transparent 1px)}}
html[data-theme="light"] #bg{{opacity:.5}}
html[data-theme="light"] #dots{{opacity:.45}}
html[data-theme="light"] .grain{{opacity:.014}}
html[data-theme="light"] h1{{background:linear-gradient(90deg,#171722 0%,#0891b2 55%,#7c3aed 100%);-webkit-background-clip:text;background-clip:text}}
html[data-theme="light"] .stats i{{background:rgba(20,20,40,.3)}}
html[data-theme="light"] button.primary{{color:#fff}}
html[data-theme="light"] button.primary:hover{{background:#2a2a3a;color:#fff}}
html[data-theme="light"] #addBtn,html[data-theme="light"] #themeBtn{{box-shadow:0 8px 24px rgba(40,40,80,.16)}}
html[data-theme="light"] #addPanel{{box-shadow:0 18px 50px rgba(40,40,80,.2)}}
html[data-theme="light"] #addForm input{{background:#fff}}
html[data-theme="light"] .chip{{background:rgba(255,255,255,.65)}}
html[data-theme="light"] .chip:hover{{border-color:rgba(14,116,144,.5)}}
html[data-theme="light"] .sec-head{{background:linear-gradient(180deg,rgba(244,245,250,.9) 55%,rgba(244,245,250,0))}}
html[data-theme="light"] .sec-head h2,html[data-theme="light"] .cat-top h2{{background:linear-gradient(135deg,#0891b2,#7c3aed);-webkit-background-clip:text;background-clip:text;filter:drop-shadow(0 2px 10px rgba(8,145,178,.18))}}
html[data-theme="light"] .count{{background:rgba(20,20,40,.05)}}
html[data-theme="light"] .rule{{background:linear-gradient(90deg,rgba(8,145,178,.4),rgba(124,58,237,.4),rgba(20,20,40,.06))}}
html[data-theme="light"] .card{{background:linear-gradient(180deg,rgba(255,255,255,.85),rgba(255,255,255,.55)),var(--card);box-shadow:0 2px 10px rgba(40,40,80,.07)}}
html[data-theme="light"] .card:hover{{background:var(--card-hover);border-color:rgba(124,58,237,.35);box-shadow:0 14px 34px rgba(40,40,80,.14),0 8px 28px rgba(124,58,237,.12)}}
html[data-theme="light"] .badge{{box-shadow:inset 0 0 0 1px rgba(20,20,40,.08),0 5px 16px rgba(40,40,80,.14)}}
html[data-theme="light"] #tip{{border-color:rgba(20,20,40,.1);background:rgba(255,255,255,.96);box-shadow:0 14px 36px rgba(40,40,80,.18)}}
html[data-theme="light"] #tip .tip-name{{background:linear-gradient(90deg,#0891b2,#7c3aed);-webkit-background-clip:text;background-clip:text}}
html[data-theme="light"] #splash{{background:#f4f5fa}}
html[data-theme="light"] #splash .s-eyebrow{{color:#65657a}}
html[data-theme="light"] #splash .s-count{{color:#171722}}
html[data-theme="light"] #splash .s-count small{{color:#0891b2}}
html[data-theme="light"] #splash .s-bar{{background:rgba(20,20,40,.14)}}
html[data-theme="light"] .section{{background:linear-gradient(160deg,rgba(255,255,255,.75),rgba(255,255,255,.4) 55%),rgba(255,255,255,.55);box-shadow:0 10px 34px rgba(40,40,80,.09)}}
html[data-theme="light"] .section::before{{background:radial-gradient(420px circle at var(--mx,50%) var(--my,50%),rgba(124,58,237,.1),rgba(8,145,178,.05) 45%,transparent 70%)}}
html[data-theme="light"] .section:hover{{border-color:rgba(124,58,237,.35);box-shadow:0 18px 44px rgba(40,40,80,.13),0 10px 36px rgba(124,58,237,.1)}}
html[data-theme="light"] .section:not(.collapsed){{border-color:rgba(8,145,178,.4)}}
html[data-theme="light"] .mini{{box-shadow:inset 0 0 0 1px rgba(20,20,40,.08),0 4px 12px rgba(40,40,80,.16)}}
html[data-theme="light"] .card.expanded{{border-color:rgba(8,145,178,.45);box-shadow:0 16px 38px rgba(40,40,80,.14),0 8px 28px rgba(124,58,237,.1)}}
html[data-theme="light"] .detail-btn{{background:rgba(20,20,40,.05)}}
html[data-theme="light"] .detail-btn:hover{{border-color:rgba(14,116,144,.5);background:rgba(14,116,144,.08)}}
html[data-theme="light"] .d-cat{{border-color:rgba(14,116,144,.4)}}
html[data-theme="light"] ::-webkit-scrollbar-thumb{{background:rgba(20,20,40,.2)}}
html[data-theme="light"] ::-webkit-scrollbar-thumb:hover{{background:rgba(20,20,40,.32)}}


#progress{{position:fixed;top:0;left:0;height:3px;width:0;z-index:70;background:linear-gradient(90deg,#00e0ff,#7c3aed)}}
.wrap{{max-width:1180px}}
header{{min-height:72svh;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:72px 0 40px;position:relative}}
h1{{font-size:clamp(44px,8vw,84px)}}
.sub{{font-size:clamp(15px,2.4vw,19px)}}
.scroll-hint{{margin-top:44px;color:var(--faint);font-size:12px;letter-spacing:.3em;text-transform:uppercase;animation:hint 2s ease-in-out infinite}}
@keyframes hint{{0%,100%{{transform:translateY(0);opacity:.55}}50%{{transform:translateY(8px);opacity:1}}}}
.chips{{touch-action:pan-x pan-y;position:sticky;top:10px;z-index:30;padding:8px;border:1px solid var(--border);border-radius:999px;background:var(--panel);backdrop-filter:blur(12px);box-shadow:0 12px 34px rgba(0,0,0,.28)}}
.chip.active{{color:#04121a;background:linear-gradient(90deg,#67eaff,#a78bfa);border-color:transparent;font-weight:700}}
.chip.active span{{color:rgba(4,18,26,.65)}}
#toggleAll{{display:none}}
main{{display:block;padding:10px 0 30px}}
.section{{margin:0 0 clamp(56px,10vh,110px);border-radius:28px;scroll-margin-top:84px;overflow:visible}}
.cat-head{{position:sticky;top:74px;z-index:6;padding:20px 24px 14px;border-radius:28px 28px 0 0;background:linear-gradient(180deg,var(--panel),transparent);backdrop-filter:blur(10px);cursor:default}}
.cat-top h2{{font-size:clamp(20px,3.4vw,30px)}}
.preview,.chev{{display:none!important}}
.section .grid{{grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px;padding:10px 22px 26px}}
.grid .card{{animation:none;opacity:0;transform:translateY(26px) scale(.985);transition:opacity .65s cubic-bezier(.16,1,.3,1),transform .65s cubic-bezier(.16,1,.3,1),background .22s,border-color .22s,box-shadow .22s;transition-delay:calc(var(--d,0)*45ms),calc(var(--d,0)*45ms),0s,0s,0s}}
.grid .card.in{{opacity:1;transform:none}}
.grid .card.in:hover{{transform:translateY(-3px)}}
.reveal{{transform:translateY(48px) scale(.99)}}
@media(max-width:760px){{header{{min-height:58svh;padding:56px 0 28px}}.chips{{top:calc(8px + env(safe-area-inset-top));width:100%;max-width:100%;flex-wrap:nowrap;justify-content:flex-start;overflow-x:auto;overflow-y:hidden;padding:6px;gap:6px;border-radius:18px;margin:0 auto 18px;scroll-padding-inline:6px;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain}}.chip{{flex:0 0 auto;min-height:40px;padding:8px 12px;font-size:12.5px;white-space:nowrap}}.cat-head{{top:calc(66px + env(safe-area-inset-top));padding:16px 16px 10px}}.section{{scroll-margin-top:calc(78px + env(safe-area-inset-top));margin-bottom:52px;border-radius:22px}}.section .grid{{grid-template-columns:repeat(3,1fr);gap:10px;padding:6px 12px 18px}}}}

/* ===== Liquid Glass iteration ===== */
:root{{--glass:rgba(22,22,34,.42);--glass-strong:rgba(26,26,40,.55);--glass-border:rgba(255,255,255,.16);--glass-hi:inset 0 1px 0 rgba(255,255,255,.28),inset 0 -1px 0 rgba(255,255,255,.06),inset 1px 0 0 rgba(255,255,255,.08);--glass-shadow:0 18px 44px rgba(0,0,0,.42),0 4px 14px rgba(0,0,0,.3)}}
html[data-theme="light"]{{--glass:rgba(255,255,255,.42);--glass-strong:rgba(255,255,255,.58);--glass-border:rgba(255,255,255,.65);--glass-hi:inset 0 1px 0 rgba(255,255,255,.9),inset 0 -1px 0 rgba(20,20,60,.05),inset 1px 0 0 rgba(255,255,255,.6);--glass-shadow:0 18px 44px rgba(40,40,90,.18),0 4px 14px rgba(40,40,90,.1)}}
.chips,#addBtn,#themeBtn,#addPanel,#tip,.cat-head{{background:var(--glass);border:1px solid var(--glass-border);box-shadow:var(--glass-hi),var(--glass-shadow);backdrop-filter:blur(22px) saturate(180%);-webkit-backdrop-filter:blur(22px) saturate(180%)}}
@supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))){{.chips,#addBtn,#themeBtn,#addPanel,#tip,.cat-head{{background:var(--glass-strong)}}}}
.chips{{border-radius:999px;padding:6px;gap:2px;max-width:980px}}
.chip{{border:1px solid transparent;border-radius:999px;background:transparent;transition:background .25s,color .25s,box-shadow .25s}}
.chip:hover{{background:rgba(255,255,255,.1);border-color:rgba(255,255,255,.14)}}
html[data-theme="light"] .chip:hover{{background:rgba(255,255,255,.55)}}
.chip.active{{color:var(--text);background:linear-gradient(135deg,rgba(103,234,255,.32),rgba(167,139,250,.32));border-color:rgba(255,255,255,.35);box-shadow:inset 0 1px 0 rgba(255,255,255,.5),0 6px 18px rgba(124,58,237,.25);font-weight:700}}
html[data-theme="light"] .chip.active{{color:#171722;background:linear-gradient(135deg,rgba(103,234,255,.45),rgba(167,139,250,.45))}}
.chip.active .chip-count{{color:inherit;opacity:.65}}
.chip-short{{display:none}}
.chip-full{{font-size:13px;color:inherit}}
.chip-count{{font-size:11px}}
.cat-head{{top:78px;border-radius:22px;margin:10px 12px 0;padding:14px 18px 10px}}
#addBtn,#themeBtn{{border-radius:50%}}
#addPanel{{border-radius:26px}}
#tip{{border-radius:16px}}
.section{{scroll-margin-top:92px}}
@media(max-width:760px){{
.chips{{position:fixed;left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom));top:auto;z-index:45;width:auto;max-width:none;margin:0;padding:6px;border-radius:999px;flex-wrap:nowrap;justify-content:flex-start;overflow-x:auto;overflow-y:hidden;scrollbar-width:none;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain;touch-action:pan-x pan-y}}
.chips::-webkit-scrollbar{{display:none}}
.chip{{flex:1 0 auto;min-height:44px;padding:8px 10px;justify-content:center}}
.chip-short{{display:inline;font-size:12.5px;font-weight:600}}
.chip-full,.chip-count{{display:none}}
.cat-head{{top:calc(8px + env(safe-area-inset-top));margin:8px 8px 0;padding:12px 14px 8px;border-radius:18px}}
.section{{scroll-margin-top:calc(16px + env(safe-area-inset-top))}}
body{{padding-bottom:calc(86px + env(safe-area-inset-bottom))}}
#addBtn{{bottom:calc(88px + env(safe-area-inset-bottom));right:16px}}
#addPanel{{bottom:calc(152px + env(safe-area-inset-bottom))}}
}}


/* ===== Layout tightening (Leo screenshot feedback) ===== */
.wrap{{max-width:1080px;padding:0 20px}}
header{{min-height:52svh;padding:44px 0 20px;justify-content:center}}
h1{{font-size:clamp(40px,6.5vw,68px);line-height:1.08}}
.sub{{margin:14px 0 2px}}
.stats{{margin-top:14px}}
.scroll-hint{{margin-top:26px}}
.chips{{margin:0 auto 20px;top:12px}}
main{{padding:0 0 8px}}
.section{{margin:0 0 clamp(28px,4.5vh,44px);scroll-margin-top:88px;border-radius:24px}}
.cat-head{{top:76px;margin:10px 10px 4px;padding:12px 18px 10px;background:var(--glass-strong)}}
.cat-top h2{{font-size:clamp(18px,2.6vw,24px)}}
.section .grid{{grid-template-columns:repeat(auto-fill,minmax(212px,1fr));gap:14px;padding:12px 18px 20px}}
.card-main{{padding:15px 42px 15px 15px}}
footer{{margin-top:4px;padding:26px 24px 34px}}
@media(max-width:760px){{
.wrap{{padding:0 14px}}
header{{min-height:44svh;padding:40px 0 16px}}
h1{{font-size:clamp(34px,10vw,44px)}}
.scroll-hint{{margin-top:20px}}
.section{{margin-bottom:28px;scroll-margin-top:calc(72px + env(safe-area-inset-top));border-radius:20px}}
.cat-head{{top:calc(8px + env(safe-area-inset-top));margin:8px 8px 2px;padding:11px 14px 9px}}
.section .grid{{grid-template-columns:repeat(3,1fr);gap:10px;padding:10px 10px 16px}}
body{{padding-bottom:calc(112px + env(safe-area-inset-bottom))}}
footer{{margin-top:0;padding:24px 16px 20px}}
}}

@media(prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}.scroll-hint{{animation:none}}.grid .card{{opacity:1;transform:none;transition:none}}}}

/* theme button inside nav (not fixed) */
#themeBtn{{position:relative;top:auto;right:auto;flex:0 0 auto;width:40px;height:40px;min-height:40px;margin-left:4px;align-self:center}}
@media(max-width:760px){{#themeBtn{{position:sticky;right:0;z-index:2;width:44px;height:44px;min-height:44px;margin-left:2px;background:var(--glass-strong)}}}}

/* ===== Sidebar (web) + fixed-height bottom bar (mobile) ===== */
/* Root cause of giant ellipse: layout layer set .chips{{top:12px}} unconditionally,
   overriding mobile top:auto, so fixed nav had both top+bottom and stretched full height. */
@media(min-width:901px){{
.chips{{position:fixed;left:16px;top:16px;bottom:16px;right:auto;z-index:45;width:224px;max-width:224px;height:auto;margin:0;padding:14px 10px;border-radius:26px;display:flex;flex-direction:column;flex-wrap:nowrap;justify-content:flex-start;align-items:stretch;gap:4px;overflow-x:hidden;overflow-y:auto;scrollbar-width:none}}
.chips::-webkit-scrollbar{{display:none}}
.chip{{flex:0 0 auto;width:100%;min-height:44px;height:44px;padding:0 14px;justify-content:flex-start;text-align:left;white-space:nowrap}}
.chip-short{{display:none}}
.chip-full{{display:inline;font-size:13px}}
.chip-count{{display:inline;margin-left:auto}}
#themeBtn{{position:relative;top:auto;right:auto;flex:0 0 auto;width:44px;height:44px;min-height:44px;margin:auto auto 0;align-self:center}}
.wrap{{max-width:1080px;margin-left:256px;margin-right:auto;padding:0 28px}}
footer{{margin-left:256px}}
header{{min-height:46svh}}
.cat-head{{top:12px}}
.section{{scroll-margin-top:24px}}
}}
@media(max-width:900px){{
.chips{{position:fixed;left:12px;right:12px;top:auto;bottom:calc(10px + env(safe-area-inset-bottom));z-index:45;width:auto;max-width:none;height:56px;max-height:56px;margin:0;padding:6px;border-radius:999px;display:flex;flex-direction:row;flex-wrap:nowrap;justify-content:flex-start;align-items:center;gap:2px;overflow-x:auto;overflow-y:hidden;scrollbar-width:none;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain;touch-action:pan-x pan-y}}
.chips::-webkit-scrollbar{{display:none}}
.chip{{flex:0 0 auto;height:42px;min-height:42px;max-height:42px;padding:0 12px;align-self:center;justify-content:center;white-space:nowrap}}
.chip-short{{display:inline;font-size:12.5px;font-weight:600}}
.chip-full,.chip-count{{display:none}}
#themeBtn{{position:sticky;right:0;top:auto;z-index:2;flex:0 0 auto;width:42px;height:42px;min-height:42px;max-height:42px;margin-left:2px;align-self:center;background:var(--glass-strong)}}
.wrap{{margin-left:auto;max-width:1080px}}
footer{{margin-left:0}}
body{{padding-bottom:calc(92px + env(safe-area-inset-bottom))}}
#addBtn{{bottom:calc(80px + env(safe-area-inset-bottom))}}
#addPanel{{bottom:calc(144px + env(safe-area-inset-bottom))}}
.cat-head{{top:calc(8px + env(safe-area-inset-top))}}
.section{{scroll-margin-top:calc(16px + env(safe-area-inset-top))}}
}}

/* ===== Overflow/overlap fix (Leo screenshots) ===== */
.cat-head{{box-sizing:border-box;width:auto;max-width:calc(100% - 20px);margin-left:10px;margin-right:10px}}
.card,.chip,.cat-top h2{{min-width:0}}
.chip-full{{overflow:hidden;text-overflow:ellipsis}}
@media(max-width:900px){{
.chips{{overflow:hidden;padding:6px}}
.chips-scroll{{flex:1 1 auto;min-width:0;display:flex;flex-direction:row;flex-wrap:nowrap;align-items:center;gap:2px;overflow-x:auto;overflow-y:hidden;scrollbar-width:none;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain;touch-action:pan-x pan-y;padding-right:2px}}
.chips-scroll::-webkit-scrollbar{{display:none}}
#themeBtn{{position:static;flex:0 0 42px;margin-left:6px}}
.cat-head{{max-width:calc(100% - 16px);margin-left:8px;margin-right:8px}}
.section .grid{{grid-template-columns:repeat(3,minmax(0,1fr))}}
}}
@media(min-width:901px){{
.chips{{bottom:auto;height:auto;max-height:calc(100dvh - 32px);overflow:hidden}}
.chips-scroll{{flex:0 1 auto;min-height:0;display:flex;flex-direction:column;flex-wrap:nowrap;align-items:stretch;gap:4px;overflow-y:auto;overflow-x:hidden;scrollbar-width:none}}
.chips-scroll::-webkit-scrollbar{{display:none}}
#themeBtn{{margin:10px auto 2px}}
.wrap{{width:min(1080px,calc(100vw - 292px));margin-left:264px;margin-right:24px}}
footer{{margin-left:264px;margin-right:24px}}
}}
/* ===== Web: independent glass capsules + shell centered (Leo) ===== */
@media(min-width:901px){{
:root{{--shell:min(1332px,calc(100vw - 32px));--side-w:224px;--shell-gap:28px;--shell-left:calc((100vw - var(--shell)) / 2)}}
.chips{{left:var(--shell-left);top:20px;width:var(--side-w);max-width:var(--side-w);padding:0;background:transparent;border:none;box-shadow:none;backdrop-filter:none;-webkit-backdrop-filter:none;border-radius:0;overflow:visible}}
.chips-scroll{{gap:10px;padding:2px;overflow-y:auto;overflow-x:visible}}
.chip{{height:48px;min-height:48px;padding:0 18px;border-radius:999px;background:var(--glass);border:1px solid var(--glass-border);box-shadow:var(--glass-hi),var(--glass-shadow);backdrop-filter:blur(22px) saturate(180%);-webkit-backdrop-filter:blur(22px) saturate(180%)}}
.chip:hover{{background:var(--glass-strong);border-color:var(--glass-border)}}
.chip.active{{background:linear-gradient(135deg,rgba(103,234,255,.38),rgba(167,139,250,.38))}}
#themeBtn{{margin:14px auto 2px;border-radius:999px}}
.wrap{{width:calc(var(--shell) - var(--side-w) - var(--shell-gap));max-width:1080px;margin-left:calc(var(--shell-left) + var(--side-w) + var(--shell-gap));margin-right:auto;padding:0}}
footer{{width:calc(var(--shell) - var(--side-w) - var(--shell-gap));margin-left:calc(var(--shell-left) + var(--side-w) + var(--shell-gap));margin-right:auto;box-sizing:border-box}}
}}

/* ===== Measured-report fix: proportions + long-press preview ===== */
#tip{{display:none!important}}
.detail-btn,.detail,.arrow{{display:none!important}}
.cat-short{{display:none}}
.card{{-webkit-touch-callout:none}}
.card-main{{padding-right:16px}}
.info-btn{{position:absolute;top:8px;right:8px;z-index:3;width:28px;height:28px;min-height:28px;padding:0;border-radius:50%;display:grid;place-items:center;font-size:14px;line-height:1;color:var(--muted);background:var(--glass);border:1px solid var(--glass-border);box-shadow:var(--glass-hi);backdrop-filter:blur(14px) saturate(160%);-webkit-backdrop-filter:blur(14px) saturate(160%);opacity:0;pointer-events:none;transform:scale(.9);transition:opacity .18s,transform .18s,color .18s}}
.card:hover .info-btn,.card:focus-within .info-btn{{opacity:1;pointer-events:auto;transform:none}}
.info-btn:hover{{color:var(--accent)}}
#popBackdrop{{position:fixed;inset:0;z-index:64;background:rgba(0,0,0,.18);opacity:0;pointer-events:none;transition:opacity .2s}}
#popBackdrop.show{{opacity:1;pointer-events:auto}}
#pop{{position:fixed;z-index:65;width:min(360px,calc(100vw - 24px));padding:18px;border-radius:24px;background:var(--glass-strong);border:1px solid var(--glass-border);box-shadow:var(--glass-hi),var(--glass-shadow);backdrop-filter:blur(26px) saturate(190%);-webkit-backdrop-filter:blur(26px) saturate(190%);opacity:0;pointer-events:none;transform:translateY(10px) scale(.98);transition:opacity .22s cubic-bezier(.16,1,.3,1),transform .22s cubic-bezier(.16,1,.3,1)}}
#pop.show{{opacity:1;pointer-events:auto;transform:none}}
#pop h3{{margin:0 34px 6px 0;font-size:17px;line-height:1.3;word-break:break-word}}
#pop .p-desc{{margin:0 0 12px;color:var(--muted);font-size:14px;line-height:1.6}}
#pop .p-meta{{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 8px;font-size:12px}}
#pop .p-url{{margin:0 0 14px;font-size:12.5px;color:var(--faint);word-break:break-all;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
#popClose{{position:absolute;top:10px;right:10px;width:32px;height:32px;min-height:32px;padding:0;border-radius:50%;display:grid;place-items:center;font-size:15px;color:var(--muted);background:rgba(255,255,255,.06)}}
@media(min-width:1200px){{
:root{{--shell:min(1280px,calc(100vw - 32px));--side-w:184px;--shell-gap:24px;--shell-left:calc((100vw - var(--shell))/2)}}
.chips{{left:var(--shell-left);top:50%;transform:translateY(-50%);width:var(--side-w);max-width:var(--side-w)}}
.chips-scroll{{gap:8px}}
.chip{{height:42px;min-height:42px;padding:0 16px;width:100%}}
.chip-full{{font-size:13.5px}}
.wrap{{width:calc(var(--shell) - var(--side-w) - var(--shell-gap));max-width:none;margin-left:calc(var(--shell-left) + var(--side-w) + var(--shell-gap));padding:0}}
footer{{width:calc(var(--shell) - var(--side-w) - var(--shell-gap));margin-left:calc(var(--shell-left) + var(--side-w) + var(--shell-gap))}}
header{{min-height:240px;padding:36px 0 24px;align-items:flex-start;text-align:left;justify-content:center}}
.eyebrow{{justify-content:flex-start}}
.stats{{justify-content:flex-start}}
.scroll-hint{{display:none}}
.section .grid{{grid-template-columns:repeat(5,minmax(0,1fr));gap:14px;padding:12px 18px 20px}}
.cat-head{{height:48px;min-height:48px;max-height:48px;margin:10px 10px 2px;padding:0 18px;justify-content:center}}
.cat-top{{flex-wrap:nowrap;min-width:0}}
.cat-top h2{{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.count{{flex:0 0 auto;white-space:nowrap}}
}}
@media(min-width:901px) and (max-width:1199px){{
:root{{--shell:calc(100vw - 32px);--side-w:160px;--shell-gap:20px;--shell-left:16px}}
.chips{{left:var(--shell-left);top:50%;transform:translateY(-50%);width:var(--side-w);max-width:var(--side-w)}}
.chips-scroll{{gap:8px}}
.chip{{height:42px;min-height:42px;padding:0 14px;width:100%}}
.chip-full{{font-size:12.5px}}
.wrap{{width:calc(var(--shell) - var(--side-w) - var(--shell-gap));max-width:none;margin-left:calc(var(--shell-left) + var(--side-w) + var(--shell-gap));padding:0}}
footer{{width:calc(var(--shell) - var(--side-w) - var(--shell-gap));margin-left:calc(var(--shell-left) + var(--side-w) + var(--shell-gap))}}
header{{min-height:230px;padding:32px 0 22px;align-items:flex-start;text-align:left;justify-content:center}}
.eyebrow,.stats{{justify-content:flex-start}}
.scroll-hint{{display:none}}
.section .grid{{grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;padding:12px 16px 20px}}
.cat-head{{height:48px;min-height:48px;max-height:48px;margin:10px 10px 2px;padding:0 16px;justify-content:center}}
.cat-top{{flex-wrap:nowrap;min-width:0}}
.cat-top h2{{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.count{{flex:0 0 auto;white-space:nowrap}}
}}
@media(max-width:900px){{
.wrap{{padding:0 16px}}
header{{min-height:0;padding:calc(52px + env(safe-area-inset-top)) 0 18px;justify-content:flex-start;position:relative}}
.eyebrow{{margin-bottom:10px}}
h1{{font-size:36px;line-height:1.15}}
.sub{{margin:10px 0 2px;font-size:14.5px}}
.stats{{margin-top:10px}}
.scroll-hint{{display:none}}
#themeBtn.in-hero{{position:absolute;top:calc(2px + env(safe-area-inset-top));right:0;width:42px;height:42px;min-height:42px;margin:0;z-index:5}}
.section{{margin-bottom:26px;border-radius:20px}}
.cat-head{{height:46px;min-height:46px;max-height:46px;width:auto;max-width:calc(100% - 16px);margin:8px 8px 2px;padding:0 14px;justify-content:center;border-radius:16px}}
.cat-top{{flex-wrap:nowrap;min-width:0;width:100%}}
.cat-top h2{{font-size:15px;letter-spacing:.06em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}}
.cat-full{{display:none}}
.cat-short{{display:inline}}
.count{{flex:0 0 auto;white-space:nowrap;margin-left:auto}}
.section .grid{{grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;padding:10px 10px 16px}}
.card-main{{padding:14px 6px 13px;min-height:104px}}
.name{{font-size:12px;line-height:1.35;word-break:normal;overflow-wrap:normal;hyphens:none}}
.meta{{width:100%;min-width:0}}
.info-btn{{display:none}}
.chips{{left:12px;right:12px;height:54px;max-height:54px;padding:6px}}
.chips-scroll{{gap:2px;padding-right:0;overflow-x:hidden}}
.chip{{flex:1 1 0;min-width:0;height:42px;min-height:42px;max-height:42px;padding:0 2px}}
.chip-short{{font-size:11.5px;white-space:nowrap}}
body{{padding-bottom:calc(84px + env(safe-area-inset-bottom))}}
footer{{margin-top:0;padding:24px 72px 26px}}
#addBtn{{bottom:calc(80px + env(safe-area-inset-bottom));right:16px}}
#pop{{left:12px;right:12px;bottom:calc(78px + env(safe-area-inset-bottom));width:auto;transform:translateY(16px)}}
#pop.show{{transform:none}}
}}
@media(prefers-reduced-motion:reduce){{#pop,#popBackdrop,.info-btn{{transition:none}}}}

/* ===== Remove outer frame around web sidebar capsules (Leo) ===== */
@media(min-width:901px){{
.chips,.chips-scroll{{background:transparent!important;border:none!important;box-shadow:none!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important;border-radius:0!important}}
.chips{{padding:0!important;overflow:visible!important}}
.chips-scroll{{gap:12px;padding:8px 6px;overflow-y:auto;overflow-x:visible}}
.chip{{box-shadow:var(--glass-hi),0 6px 18px rgba(20,16,60,.10)!important}}
}}

/* ===== Back-to-top capsule (Leo) ===== */
#topBtn{{display:flex;align-items:center;justify-content:center;gap:6px;color:var(--muted);background:var(--glass);border:1px solid var(--glass-border);box-shadow:var(--glass-hi),0 6px 18px rgba(20,16,60,.10);backdrop-filter:blur(22px) saturate(180%);-webkit-backdrop-filter:blur(22px) saturate(180%);cursor:pointer;opacity:0;pointer-events:none;transform:translateY(6px);transition:opacity .25s,transform .25s,color .2s,background .2s}}
#topBtn.show{{opacity:1;pointer-events:auto;transform:none}}
#topBtn:hover{{color:var(--accent);background:var(--glass-strong)}}
#topBtn:active{{transform:scale(.96)}}
#topBtn .top-arrow{{font-size:15px;line-height:1}}
#topBtn .top-text{{font-size:13px;font-weight:600;letter-spacing:.04em}}
@supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))){{#topBtn{{background:var(--glass-strong)}}}}
@media(min-width:901px){{
#topBtn{{width:calc(100% - 12px);height:42px;min-height:42px;margin:12px 6px 2px;padding:0 16px;border-radius:999px}}
}}
@media(max-width:900px){{
#topBtn{{position:fixed;left:16px;bottom:calc(80px + env(safe-area-inset-bottom));z-index:45;width:44px;height:44px;min-height:44px;padding:0;border-radius:50%}}
#topBtn .top-text{{display:none}}
#topBtn .top-arrow{{font-size:17px}}
}}
@media(prefers-reduced-motion:reduce){{#topBtn{{transition:none;transform:none}}}}


/* ===== Contrast fix: dark capsules + light title capsule (Leo) ===== */
/* Dark: raise secondary text globally (footer/desc/url were --faint #6b6b78, ~3.9:1) */
html:not([data-theme="light"]){{--muted:#bcbcc9;--faint:#a2a2b0}}
html:not([data-theme="light"]) .chip{{color:#f0f0f5;font-weight:560;background:rgba(40,40,60,.58);border-color:rgba(255,255,255,.24);box-shadow:inset 0 1px 0 rgba(255,255,255,.30),0 6px 18px rgba(0,0,0,.35)!important}}
html:not([data-theme="light"]) .chip .chip-count,html:not([data-theme="light"]) .chip .chip-short,html:not([data-theme="light"]) .chip .chip-full{{color:inherit;opacity:1}}
html:not([data-theme="light"]) .chip .chip-count{{color:#cfcfdd;font-weight:600}}
html:not([data-theme="light"]) .chip:hover{{color:#fff;background:rgba(56,56,80,.66);border-color:rgba(255,255,255,.36)}}
html:not([data-theme="light"]) .chip.active{{color:#0d1526;background:linear-gradient(135deg,rgba(103,234,255,.88),rgba(167,139,250,.88));border-color:rgba(255,255,255,.55);font-weight:750}}
html:not([data-theme="light"]) .chip.active .chip-count{{color:rgba(13,21,38,.80)}}
html:not([data-theme="light"]) #themeBtn,html:not([data-theme="light"]) #topBtn{{color:#f0f0f5;border-color:rgba(255,255,255,.24)}}
html:not([data-theme="light"]) .cat-head{{background:rgba(32,32,50,.58);border-color:rgba(255,255,255,.20)}}
html:not([data-theme="light"]) .count{{color:#cfcfdd;background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.16)}}
html:not([data-theme="light"]) .chips{{border-color:rgba(255,255,255,.22)}}
@media(max-width:900px){{html:not([data-theme="light"]) .chips{{background:rgba(32,32,50,.62)}}}}
/* Light: title capsule blends in — more transparent, softer shadow/border, calmer type */
html[data-theme="light"]{{--faint:#55556a}}
html[data-theme="light"] .cat-head{{background:rgba(255,255,255,.30);border-color:rgba(20,20,60,.07);box-shadow:inset 0 1px 0 rgba(255,255,255,.75),0 4px 14px rgba(40,40,90,.06);backdrop-filter:blur(18px) saturate(160%);-webkit-backdrop-filter:blur(18px) saturate(160%)}}
html[data-theme="light"] .cat-top h2{{font-size:17px;font-weight:750;letter-spacing:.07em;filter:none}}
@media(max-width:900px){{html[data-theme="light"] .cat-top h2{{font-size:15px}}}}
html[data-theme="light"] .count{{color:#45455a;background:rgba(20,20,60,.05);border-color:rgba(20,20,60,.08)}}
html[data-theme="light"] .chip{{color:#26263a;background:rgba(255,255,255,.40);border-color:rgba(20,20,60,.09);box-shadow:inset 0 1px 0 rgba(255,255,255,.8),0 4px 14px rgba(40,40,90,.07)!important}}
html[data-theme="light"] .chip .chip-count{{color:#55556a;opacity:1}}
html[data-theme="light"] .chip:hover{{color:#171722;background:rgba(255,255,255,.62)}}
html[data-theme="light"] .chip.active{{color:#14142a;background:linear-gradient(135deg,rgba(103,234,255,.55),rgba(167,139,250,.55));border-color:rgba(20,20,60,.10)}}
html[data-theme="light"] .chip.active .chip-count{{color:rgba(20,20,42,.75)}}
html[data-theme="light"] #themeBtn,html[data-theme="light"] #topBtn{{color:#33334a}}

</style></head><body><div id="progress"></div><canvas id="bg" aria-hidden="true"></canvas><canvas id="dots" aria-hidden="true"></canvas><div class="grain" aria-hidden="true"></div><div id="splash" aria-hidden="true"><p class="s-eyebrow">Leo · Index</p><div class="s-count"><span id="sNum">0</span><small>%</small></div><div class="s-bar"><div class="s-fill" id="sFill"></div></div></div><div class="wrap"><header><p class="eyebrow">Leo · Index</p><h1>{esc(DATA['title'])}</h1><p class="sub">{esc(DATA['desc'])}</p><p class="stats"><span>{total} 个链接</span><i></i><span>{len(secs)} 个分类</span><i></i><span>大家可添加</span></p>
<p class="scroll-hint">Scroll \u2193</p></header><nav class="chips" aria-label="分类导航"><div class="chips-scroll">{chips}</div><button id="themeBtn" type="button" aria-label="切换到亮色主题" aria-pressed="false" title="切换亮/暗主题"><svg class="ico-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><svg class="ico-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button><button id="topBtn" type="button" aria-label="返回顶部" title="返回顶部"><span class="top-arrow" aria-hidden="true">\u2191</span><span class="top-text">Top</span></button><button class="chip chip-all" type="button" id="toggleAll">全部展开</button></nav>
<main>{''.join(parts)}</main></div>
<footer><p style="margin:0 0 6px;color:var(--muted)">Leo's Index</p><p style="margin:0">{total} 个链接 · 大家都能添加，只能加不能删</p></footer>
<div id="tip" role="tooltip" hidden></div>
<button id="addBtn" type="button" aria-label="添加链接" aria-expanded="false" title="添加链接">＋</button>
<div id="addPanel" hidden><h3>添加链接</h3><form id="addForm"><input id="fTitle" placeholder="标题" maxlength="80" required>
<input id="fUrl" placeholder="https://…" maxlength="500" required>
<input id="fDesc" placeholder="一句话介绍（可选）" maxlength="80">
<input id="fCat" placeholder="分类（可填新分类）" maxlength="40" list="cats"><datalist id="cats">{cats}</datalist>
<div class="row"><button class="primary" type="submit">添加</button><button type="button" id="cancelBtn">取消</button></div></form><p id="msg"></p></div>
<script>
(()=>{{const cv=document.getElementById('bg'),ctx=cv.getContext('2d');
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
let W=0,H=0,stars=[],raf=0,last=0;
const blobs=[
{{x:.02,y:-.05,r:.52,c:'124,58,237',a:.20,px:.04,py:.03,sx:.00008,sy:.00006,p:0}},
{{x:.98,y:.92,r:.46,c:'0,224,255',a:.11,px:.03,py:.04,sx:.00006,sy:.00008,p:2.1}},
{{x:.5,y:1.02,r:.58,c:'124,58,237',a:.10,px:.05,py:.02,sx:.00005,sy:.00007,p:4.2}}];
for(const b of blobs){{const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');
const gr=g.createRadialGradient(128,128,0,128,128,128);
gr.addColorStop(0,'rgba('+b.c+','+b.a+')');gr.addColorStop(.45,'rgba('+b.c+','+(b.a*.42)+')');gr.addColorStop(1,'rgba('+b.c+',0)');
g.fillStyle=gr;g.fillRect(0,0,256,256);b.sprite=c;}}
function resize(){{W=innerWidth;H=innerHeight;const dpr=Math.min(devicePixelRatio||1,W*H>2200000?1.5:2);
cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);
const n=Math.min(110,Math.round(W*H/16000));stars=[];
for(let i=0;i<n;i++)stars.push({{x:Math.random()*W,y:Math.random()*H,r:.55+Math.random()*1,p:Math.random()*6.28,s:.0004+Math.random()*.0008}});}}
function draw(t){{ctx.clearRect(0,0,W,H);const R=Math.max(W,H);
for(const b of blobs){{const x=(b.x+Math.sin(t*b.sx+b.p)*b.px)*W,y=(b.y+Math.cos(t*b.sy+b.p)*b.py)*H,r=b.r*R;
ctx.drawImage(b.sprite,x-r,y-r,r*2,r*2);}}
for(const s of stars){{const a=.10+.34*(.5+.5*Math.sin(t*s.s+s.p));
ctx.beginPath();ctx.arc(s.x,s.y,s.r,0,6.283);ctx.fillStyle='rgba(240,239,232,'+a+')';ctx.fill();}}}}
function loop(t){{raf=requestAnimationFrame(loop);last=t;draw(t);}}
function start(){{if(reduced){{draw(12000);return;}}if(!raf)raf=requestAnimationFrame(loop);}}
function stop(){{cancelAnimationFrame(raf);raf=0;}}
let rt;addEventListener('resize',()=>{{clearTimeout(rt);rt=setTimeout(()=>{{resize();if(reduced)draw(12000);}},150);}});
document.addEventListener('visibilitychange',()=>document.hidden?stop():start());
resize();start();}})();
</script>
<script>
const form=document.getElementById('addForm'),msg=document.getElementById('msg'),panel=document.getElementById('addPanel'),addBtn=document.getElementById('addBtn');
function setPanel(open){{panel.hidden=!open;addBtn.setAttribute('aria-expanded',String(open));if(open)fTitle.focus();}}
addBtn.onclick=e=>{{e.stopPropagation();setPanel(panel.hidden);}};
document.getElementById('cancelBtn').onclick=()=>setPanel(false);
document.addEventListener('pointerdown',e=>{{if(!panel.hidden&&!panel.contains(e.target)&&e.target!==addBtn)setPanel(false);}});
document.addEventListener('keydown',e=>{{if(e.key==='Escape')setPanel(false);}});
form.onsubmit=async e=>{{e.preventDefault();msg.className='';msg.textContent='提交中…';
const r=await fetch('/api/add',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{title:fTitle.value,url:fUrl.value,section:fCat.value,desc:fDesc.value}})}});
const j=await r.json().catch(()=>({{}}));
if(r.ok){{msg.className='ok';msg.textContent='添加成功，刷新中…';
try{{const cat=fCat.value.trim()||'大家添加的';
const open=new Set(JSON.parse(localStorage.getItem('leo-index-open-v2')||'[]'));open.add(cat);
localStorage.setItem('leo-index-open-v2',JSON.stringify([...open]));
sessionStorage.setItem('leo-index-jump',cat);}}catch(e){{}}
setTimeout(()=>location.reload(),600);}}else{{msg.className='err';msg.textContent=j.error||'添加失败';}}}};
</script>
<script>
(()=>{{const sp=document.getElementById('splash'),num=document.getElementById('sNum'),fill=document.getElementById('sFill');
if(matchMedia('(prefers-reduced-motion: reduce)').matches){{sp.remove();return;}}
let done=false;const t0=performance.now(),DUR=720;
function finish(){{if(done)return;done=true;num.textContent='100';fill.style.width='100%';
sp.classList.add('done');setTimeout(()=>sp.remove(),520);}}
function tick(t){{if(done)return;const k=Math.min((t-t0)/DUR,1),e=1-Math.pow(1-k,4),v=Math.round(e*100);
num.textContent=v;fill.style.width=v+'%';if(k<1)requestAnimationFrame(tick);else finish();}}
requestAnimationFrame(tick);
addEventListener('pointerdown',finish,{{once:true}});
addEventListener('keydown',finish,{{once:true}});
setTimeout(finish,1600);}})();
</script>
<script>
(()=>{{const cv=document.getElementById('dots'),ctx=cv.getContext('2d');
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
let W=0,H=0,cols=0,rows=0,pts=[],raf=0,last=0,px=-1e4,py=-1e4,tx=-1e4,ty=-1e4,active=false;
function build(){{W=innerWidth;H=innerHeight;const dpr=Math.min(devicePixelRatio||1,W*H>2200000?1.5:2);
cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);
const gap=Math.max(32,Math.sqrt(W*H/1800));
cols=Math.ceil(W/gap)+1;rows=Math.ceil(H/gap)+1;pts=[];
for(let r=0;r<rows;r++)for(let c=0;c<cols;c++)
pts.push({{hx:c*gap,hy:r*gap,x:c*gap,y:r*gap,vx:0,vy:0}});}}
function frame(t){{raf=0;const dt=last?Math.min((t-last)/16.667,2.5):1;last=t;
if(active){{if(px<-9000){{px=tx;py=ty;}}const k=1-Math.pow(.58,dt);px+=(tx-px)*k;py+=(ty-py)*k;}}
ctx.clearRect(0,0,W,H);let moving=false;const R=175,R2=R*R,damp=Math.pow(.84,dt);
for(const p of pts){{
p.vx+=(p.hx-p.x)*.055*dt;p.vy+=(p.hy-p.y)*.055*dt;
const dx=p.x-px,dy=p.y-py,d2=dx*dx+dy*dy;
if(d2<R2&&d2>1){{const d=Math.sqrt(d2),f=(1-d/R)*2.7*dt;p.vx+=dx/d*f;p.vy+=dy/d*f;}}
p.vx*=damp;p.vy*=damp;p.x+=p.vx*dt;p.y+=p.vy*dt;
p.disp=Math.min(Math.hypot(p.x-p.hx,p.y-p.hy)/24,1);
if(Math.abs(p.vx)+Math.abs(p.vy)>.025||Math.abs(p.x-p.hx)+Math.abs(p.y-p.hy)>.25)moving=true;}}
const buckets=[[],[],[],[]];
for(let i=0;i<pts.length;i++){{const p=pts[i];
if(i+1<pts.length&&(i+1)%cols!==0){{const q=pts[i+1],m=Math.max(p.disp,q.disp);
if(m>.1)buckets[Math.min(3,(m*4)|0)].push(p.x,p.y,q.x,q.y);}}
if(i+cols<pts.length){{const q=pts[i+cols],m=Math.max(p.disp,q.disp);
if(m>.1)buckets[Math.min(3,(m*4)|0)].push(p.x,p.y,q.x,q.y);}}}}
ctx.lineWidth=.85;
for(let b=0;b<4;b++){{const a=buckets[b];if(!a.length)continue;ctx.beginPath();
for(let i=0;i<a.length;i+=4){{ctx.moveTo(a[i],a[i+1]);ctx.lineTo(a[i+2],a[i+3]);}}
ctx.strokeStyle='rgba(0,224,255,'+(.06+b*.063)+')';ctx.stroke();}}
ctx.beginPath();
for(const p of pts)if(p.disp<=.1){{ctx.moveTo(p.x+1.15,p.y);ctx.arc(p.x,p.y,1.15,0,6.283);}}
ctx.fillStyle='rgba(99,102,241,.16)';ctx.fill();
for(const p of pts){{if(p.disp<=.1)continue;const d=p.disp;
ctx.beginPath();ctx.arc(p.x,p.y,1.15+d*1.8,0,6.283);
ctx.fillStyle='rgba('+Math.round(99-99*d)+','+Math.round(102+122*d)+','+Math.round(241+14*d)+','+(.12+d*.5)+')';ctx.fill();}}
if(moving||active)raf=requestAnimationFrame(frame);else last=0;}}
function wake(){{if(reduced)return;if(!raf)raf=requestAnimationFrame(frame);}}
addEventListener('pointermove',e=>{{tx=e.clientX;ty=e.clientY;active=true;wake();}},{{passive:true}});
addEventListener('pointerdown',e=>{{tx=e.clientX;ty=e.clientY;active=true;wake();}},{{passive:true}});
addEventListener('pointerup',()=>{{active=false;}},{{passive:true}});
document.documentElement.addEventListener('pointerleave',()=>{{px=tx=-1e4;py=ty=-1e4;active=false;wake();}});
let rt;addEventListener('resize',()=>{{clearTimeout(rt);rt=setTimeout(()=>{{build();wake();if(reduced)frame(performance.now());}},150);}});
document.addEventListener('visibilitychange',()=>{{if(document.hidden){{cancelAnimationFrame(raf);raf=0;}}else wake();}});
build();frame(performance.now());}})();
</script>
<script>
(()=>{{const tip=document.getElementById('tip');
let hoverTimer=0,pressTimer=0,pressCard=null,startX=0,startY=0,suppressClick=false,shownByPress=false;
function show(card){{if(card.classList.contains('expanded'))return;const text=card.dataset.tip;if(!text)return;
tip.textContent='';const tn=document.createElement('span');tn.className='tip-name';tn.textContent=card.dataset.name||'';
const td=document.createElement('span');td.className='tip-desc';td.textContent=text;
if(card.dataset.name)tip.appendChild(tn);tip.appendChild(td);tip.hidden=false;tip.classList.remove('show');
const r=card.getBoundingClientRect(),tw=tip.offsetWidth,th=tip.offsetHeight;
let left=r.left+r.width/2-tw/2;left=Math.max(8,Math.min(left,innerWidth-tw-8));
let top=r.top-th-10;if(top<8)top=r.bottom+10;
tip.style.left=left+'px';tip.style.top=top+'px';
requestAnimationFrame(()=>tip.classList.add('show'));}}
function hide(){{clearTimeout(hoverTimer);tip.classList.remove('show');tip.hidden=true;shownByPress=false;}}
const fine=matchMedia('(hover:hover) and (pointer:fine)').matches;
document.addEventListener('mouseover',e=>{{if(!fine)return;if(e.target.closest('.detail-btn,.detail')){{hide();return;}}const card=e.target.closest('.card');if(!card)return;
clearTimeout(hoverTimer);hoverTimer=setTimeout(()=>show(card),300);}});
document.addEventListener('mouseout',e=>{{if(!fine)return;const card=e.target.closest('.card');
if(card&&!card.contains(e.relatedTarget))hide();}});
document.addEventListener('focusin',e=>{{if(e.target.closest&&e.target.closest('.card-main')){{const card=e.target.closest('.card');if(card)show(card);}}}});
document.addEventListener('focusout',e=>{{if(e.target.closest&&e.target.closest('.card'))hide();}});
document.addEventListener('contextmenu',e=>{{if(e.target.closest('.card'))e.preventDefault();}});
document.addEventListener('pointerdown',e=>{{if(e.target.closest('.detail-btn,.detail')){{hide();return;}}const card=e.target.closest('.card');
if(!card){{hide();return;}}
if(e.pointerType==='mouse')return;
pressCard=card;startX=e.clientX;startY=e.clientY;shownByPress=false;
clearTimeout(pressTimer);
pressTimer=setTimeout(()=>{{suppressClick=true;shownByPress=true;show(card);}},450);}},{{passive:true}});
document.addEventListener('pointermove',e=>{{if(pressCard&&Math.hypot(e.clientX-startX,e.clientY-startY)>10){{clearTimeout(pressTimer);pressCard=null;if(shownByPress)hide();}}}},{{passive:true}});
function endPress(){{clearTimeout(pressTimer);pressCard=null;if(shownByPress)hide();}}
document.addEventListener('pointerup',endPress,{{passive:true}});
document.addEventListener('pointercancel',endPress,{{passive:true}});
document.addEventListener('click',e=>{{if(suppressClick&&e.target.closest('.card-main')){{e.preventDefault();e.stopPropagation();suppressClick=false;}}}},true);
addEventListener('scroll',()=>{{clearTimeout(pressTimer);pressCard=null;hide();}},{{passive:true}});
addEventListener('resize',hide);}})();
</script>
<script>
(()=>{{const KEY='leo-index-open-v2';
const secs=[...document.querySelectorAll('.section')];
const byName=n=>secs.find(x=>x.dataset.name===n);
function save(){{try{{localStorage.setItem(KEY,JSON.stringify(secs.filter(x=>!x.classList.contains('collapsed')).map(x=>x.dataset.name)));}}catch(e){{}}}}
function setOpen(sec,open){{sec.classList.toggle('collapsed',!open);
const b=sec.querySelector('.sec-toggle');if(b)b.setAttribute('aria-expanded',String(open));}}
function syncAllBtn(){{const all=secs.every(x=>!x.classList.contains('collapsed'));
const btn=document.getElementById('toggleAll');if(btn)btn.textContent=all?'全部收起':'全部展开';}}
try{{const raw=localStorage.getItem(KEY);
if(raw){{const open=new Set(JSON.parse(raw));secs.forEach(x=>setOpen(x,open.has(x.dataset.name)));}}}}catch(e){{}}
secs.forEach(sec=>{{const b=sec.querySelector('.sec-toggle');
if(b)b.addEventListener('click',()=>{{setOpen(sec,sec.classList.contains('collapsed'));save();syncAllBtn();}});}});
document.querySelectorAll('.chip[data-target]').forEach(chip=>{{
chip.addEventListener('click',()=>{{const sec=byName(chip.dataset.target);if(!sec)return;
setOpen(sec,true);save();syncAllBtn();
requestAnimationFrame(()=>sec.scrollIntoView({{behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'}}));}});}});
const allBtn=document.getElementById('toggleAll');
if(allBtn)allBtn.addEventListener('click',()=>{{
const expand=secs.some(x=>x.classList.contains('collapsed'));
secs.forEach(x=>setOpen(x,expand));save();syncAllBtn();}});
syncAllBtn();
try{{const jump=sessionStorage.getItem('leo-index-jump');
if(jump){{sessionStorage.removeItem('leo-index-jump');const sec=byName(jump);
if(sec){{setOpen(sec,true);save();syncAllBtn();setTimeout(()=>sec.scrollIntoView({{block:'start'}}),80);}}}}}}catch(e){{}}
}})();
</script>
<script>
(()=>{{const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
const secs=[...document.querySelectorAll('.section.reveal')];
if(reduced||!('IntersectionObserver' in window)){{secs.forEach(x=>x.classList.add('in'));}}
else{{const io=new IntersectionObserver(es=>{{for(const e of es)if(e.isIntersecting){{e.target.classList.add('in');io.unobserve(e.target);}}}},{{threshold:.12,rootMargin:'0px 0px -6% 0px'}});
secs.forEach(x=>io.observe(x));}}
if(!reduced&&matchMedia('(hover:hover) and (pointer:fine)').matches){{
document.addEventListener('pointermove',e=>{{const sec=e.target.closest&&e.target.closest('.section');if(!sec)return;
const r=sec.getBoundingClientRect();
sec.style.setProperty('--mx',((e.clientX-r.left)/r.width*100)+'%');
sec.style.setProperty('--my',((e.clientY-r.top)/r.height*100)+'%');}},{{passive:true}});}}
if(!reduced){{const bg=document.getElementById('bg'),dots=document.getElementById('dots');let ticking=false;
addEventListener('scroll',()=>{{if(ticking)return;ticking=true;requestAnimationFrame(()=>{{ticking=false;
const y=Math.min(scrollY,2400);
bg.style.transform='scale(1.06) translateY('+(-y*.022)+'px)';
bg.style.filter='hue-rotate('+Math.min(y*.012,26)+'deg)';
dots.style.transform='translateY('+(y*.012)+'px)';}});}},{{passive:true}});}}
}})();
</script>

<script>
(()=>{{document.addEventListener('click',e=>{{
const btn=e.target.closest('.detail-btn');
if(btn){{e.preventDefault();e.stopPropagation();const card=btn.closest('.card');
const open=!card.classList.contains('expanded');
document.querySelectorAll('.card.expanded').forEach(c=>{{if(c!==card){{c.classList.remove('expanded');const b=c.querySelector('.detail-btn');if(b)b.setAttribute('aria-expanded','false');}}}});
card.classList.toggle('expanded',open);btn.setAttribute('aria-expanded',String(open));
const tip=document.getElementById('tip');if(tip){{tip.classList.remove('show');tip.hidden=true;}}
if(open)setTimeout(()=>card.scrollIntoView({{block:'nearest',behavior:'smooth'}}),80);
return;}}
const cp=e.target.closest('.d-copy');
if(cp){{const url=cp.dataset.url;const done=()=>{{cp.textContent='已复制 ✓';setTimeout(()=>cp.textContent='复制链接',1600);}};
if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(url).then(done).catch(()=>{{}});
else{{const ta=document.createElement('textarea');ta.value=url;document.body.appendChild(ta);ta.select();try{{document.execCommand('copy');done();}}catch(err){{}}ta.remove();}}}}}});
document.addEventListener('keydown',e=>{{if(e.key==='Escape'){{document.querySelectorAll('.card.expanded').forEach(c=>{{c.classList.remove('expanded');const b=c.querySelector('.detail-btn');if(b)b.setAttribute('aria-expanded','false');}});}}}});}})();
</script>

<script>
(()=>{{const btn=document.getElementById('themeBtn');if(!btn)return;
const meta=document.querySelector('meta[name="theme-color"]');
function sync(){{const light=document.documentElement.dataset.theme==='light';
btn.setAttribute('aria-pressed',String(light));
btn.setAttribute('aria-label',light?'切换到暗色主题':'切换到亮色主题');
if(meta)meta.content=light?'#f4f5fa':'#050508';}}
btn.addEventListener('click',()=>{{
const light=document.documentElement.dataset.theme!=='light';
if(light)document.documentElement.dataset.theme='light';else delete document.documentElement.dataset.theme;
try{{localStorage.setItem('leo-index-theme',light?'light':'dark');}}catch(e){{}}
sync();}});
sync();}})();
</script>

<script>
(()=>{{const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('.section').forEach(sec=>{{[...sec.querySelectorAll('.card')].forEach((c,i)=>c.style.setProperty('--d',i%12));}});
const cards=[...document.querySelectorAll('.card')];
if(reduced||!('IntersectionObserver' in window))cards.forEach(c=>c.classList.add('in'));
else{{const io=new IntersectionObserver(es=>{{for(const e of es)if(e.isIntersecting){{e.target.classList.add('in');io.unobserve(e.target);}}}},{{threshold:.08,rootMargin:'0px 0px -4% 0px'}});cards.forEach(c=>io.observe(c));}}
document.querySelectorAll('.sec-toggle').forEach(b=>b.addEventListener('click',e=>{{e.preventDefault();e.stopImmediatePropagation();}},{{capture:true}}));
const bar=document.getElementById('progress'),secs=[...document.querySelectorAll('.section')],chips=[...document.querySelectorAll('.chip[data-target]')];
let tick=false;
function onScroll(){{if(tick)return;tick=true;requestAnimationFrame(()=>{{tick=false;
const h=document.documentElement,max=h.scrollHeight-innerHeight;
bar.style.width=(max>0?scrollY/max*100:0)+'%';
let cur=null;for(const sec of secs){{if(sec.getBoundingClientRect().top<innerHeight*.42)cur=sec;}}
chips.forEach(ch=>{{const on=!!cur&&ch.dataset.target===cur.dataset.name;if(on&&!ch.classList.contains('active')){{const nav=ch.parentElement;nav.scrollTo({{left:ch.offsetLeft-(nav.clientWidth-ch.offsetWidth)/2,behavior:'smooth'}});}}ch.classList.toggle('active',on);}});}});}}
addEventListener('scroll',onScroll,{{passive:true}});onScroll();
}})();
</script>

<div id="popBackdrop" hidden></div>
<div id="pop" role="dialog" aria-modal="false" aria-label="链接详情" hidden>
<button id="popClose" type="button" aria-label="关闭详情">✕</button>
<h3 id="popName"></h3><p class="p-desc" id="popDesc"></p>
<p class="p-meta"><span class="d-cat" id="popCat"></span><span class="d-host" id="popHost"></span></p>
<p class="p-url" id="popUrl"></p>
<div class="d-actions"><a class="d-open" id="popOpen" href="#" target="_blank" rel="noopener noreferrer">打开站点 ↗</a><button class="d-copy" id="popCopy" type="button">复制链接</button></div>
</div>
<script>
(()=>{{const pop=document.getElementById('pop'),bd=document.getElementById('popBackdrop');
const nameEl=document.getElementById('popName'),descEl=document.getElementById('popDesc'),catEl=document.getElementById('popCat'),hostEl=document.getElementById('popHost'),urlEl=document.getElementById('popUrl'),openEl=document.getElementById('popOpen'),copyBtn=document.getElementById('popCopy');
let curUrl='',suppress=false,timer=0,sx=0,sy=0,pressCard=null;
document.querySelectorAll('.card').forEach(card=>{{
 const b=document.createElement('button');b.type='button';b.className='info-btn';b.textContent='ⓘ';
 b.setAttribute('aria-label','查看 '+(card.dataset.name||'')+' 详情');b.title='详情';
 b.addEventListener('click',e=>{{e.preventDefault();e.stopPropagation();openPop(card);}});
 card.appendChild(b);}});
function openPop(card){{curUrl=card.dataset.url||'';
 nameEl.textContent=card.dataset.name||'';descEl.textContent=card.dataset.desc||'';
 catEl.textContent=card.dataset.cat||'';hostEl.textContent=card.dataset.host||'';
 urlEl.textContent=curUrl;openEl.href=curUrl;copyBtn.textContent='复制链接';
 pop.hidden=false;bd.hidden=false;
 if(innerWidth>900){{const r=card.getBoundingClientRect();pop.style.left='0px';pop.style.top='0px';
  const pw=pop.offsetWidth,ph=pop.offsetHeight;
  let left=Math.max(12,Math.min(r.left+r.width/2-pw/2,innerWidth-pw-12));
  let top=r.bottom+10;if(top+ph>innerHeight-12)top=Math.max(12,r.top-ph-10);
  pop.style.left=left+'px';pop.style.top=top+'px';pop.style.bottom='auto';}}
 else{{pop.style.left='';pop.style.top='';pop.style.bottom='';}}
 requestAnimationFrame(()=>{{pop.classList.add('show');bd.classList.add('show');}});}}
function closePop(){{pop.classList.remove('show');bd.classList.remove('show');
 setTimeout(()=>{{if(!pop.classList.contains('show')){{pop.hidden=true;bd.hidden=true;}}}},230);}}
document.getElementById('popClose').addEventListener('click',closePop);
bd.addEventListener('click',closePop);
document.addEventListener('keydown',e=>{{if(e.key==='Escape')closePop();}});
addEventListener('scroll',()=>{{if(innerWidth>900&&pop.classList.contains('show'))closePop();}},{{passive:true}});
copyBtn.addEventListener('click',()=>{{const done=()=>{{copyBtn.textContent='已复制 ✓';setTimeout(()=>copyBtn.textContent='复制链接',1600);}};
 if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(curUrl).then(done).catch(()=>{{}});
 else{{const ta=document.createElement('textarea');ta.value=curUrl;document.body.appendChild(ta);ta.select();try{{document.execCommand('copy');done();}}catch(e){{}}ta.remove();}}}});
document.addEventListener('contextmenu',e=>{{if(e.target.closest('.card'))e.preventDefault();}});
document.addEventListener('pointerdown',e=>{{if(e.target.closest('.info-btn')||pop.contains(e.target))return;
 const card=e.target.closest('.card');if(!card)return;
 pressCard=card;sx=e.clientX;sy=e.clientY;clearTimeout(timer);
 timer=setTimeout(()=>{{suppress=true;openPop(card);if(navigator.vibrate)navigator.vibrate(8);}},450);}},{{passive:true}});
document.addEventListener('pointermove',e=>{{if(pressCard&&Math.hypot(e.clientX-sx,e.clientY-sy)>10){{clearTimeout(timer);pressCard=null;}}}},{{passive:true}});
['pointerup','pointercancel'].forEach(ev=>document.addEventListener(ev,()=>{{clearTimeout(timer);pressCard=null;}},{{passive:true}}));
document.addEventListener('click',e=>{{if(suppress&&e.target.closest('.card-main')){{e.preventDefault();e.stopPropagation();suppress=false;}}}},true);
/* theme button: hero on mobile, sidebar on web */
const themeBtn=document.getElementById('themeBtn'),topBtn=document.getElementById('topBtn'),nav=document.querySelector('.chips'),header=document.querySelector('header'),toggleAll=document.getElementById('toggleAll');
function placeTheme(){{if(!themeBtn)return;
 if(innerWidth<=900){{themeBtn.classList.add('in-hero');header.appendChild(themeBtn);if(topBtn)document.body.appendChild(topBtn);}}
 else{{themeBtn.classList.remove('in-hero');if(topBtn)nav.insertBefore(topBtn,toggleAll);nav.insertBefore(themeBtn,topBtn||toggleAll);}}}}
if(topBtn){{const onScrollTop=()=>topBtn.classList.toggle('show',scrollY>600);addEventListener('scroll',onScrollTop,{{passive:true}});onScrollTop();
 topBtn.addEventListener('click',()=>scrollTo({{top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'}}));}}
placeTheme();let rt;addEventListener('resize',()=>{{clearTimeout(rt);rt=setTimeout(placeTheme,120);}});
}})();
</script>
</body></html>"""

class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send_json(self,code,obj):
        b=json.dumps(obj,ensure_ascii=False).encode();self.send_response(code);self.send_header("Content-Type","application/json; charset=utf-8");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        path=urlparse(self.path).path
        if path=="/":
            b=render().encode();self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(b)));self.send_header("Cache-Control","no-store, no-cache, must-revalidate, max-age=0");self.send_header("Pragma","no-cache");self.send_header("Expires","0");self.end_headers();self.wfile.write(b);return
        m=re.fullmatch(r"/icons/([a-f0-9]{20})\.([a-z0-9]+)",path)
        if m and m.group(2) in ICON_EXTS:
            fp=os.path.join(ICON_DIR,f"{m.group(1)}.{m.group(2)}")
            if os.path.isfile(fp):
                b=open(fp,"rb").read();self.send_response(200);self.send_header("Content-Type",ICON_EXTS[m.group(2)]);self.send_header("Content-Length",str(len(b)));self.send_header("Cache-Control","public, max-age=604800, immutable");self.end_headers();self.wfile.write(b);return
        return self.send_json(404,{"error":"not found"})
    def do_POST(self):
        if urlparse(self.path).path!="/api/add": return self.send_json(404,{"error":"not found"})
        ip=self.headers.get("CF-Connecting-IP") or self.client_address[0]
        now=time.time(); hits[ip]=[t for t in hits.get(ip,[]) if now-t<3600]
        if len(hits[ip])>=10: return self.send_json(429,{"error":"添加太频繁了，过会儿再试"})
        try:
            n=min(int(self.headers.get("Content-Length") or 0),4096)
            d=json.loads(self.rfile.read(n) or b"{}")
        except Exception: return self.send_json(400,{"error":"请求格式不对"})
        title=str(d.get("title") or "").strip()[:80]; url=str(d.get("url") or "").strip()[:500]; section=str(d.get("section") or "").strip()[:40] or "大家添加的"; desc=str(d.get("desc") or "").strip()[:80]
        if not title: return self.send_json(400,{"error":"标题不能为空"})
        if not re.match(r"^https?://[^\s/$.?#].[^\s]*$",url,re.I): return self.send_json(400,{"error":"URL 必须是 http/https 开头"})
        items=load_added(); items.append({"title":title,"url":url,"section":section,"desc":desc,"ts":int(now)})
        tmp=ADDED+".tmp"; json.dump(items,open(tmp,"w",encoding="utf-8"),ensure_ascii=False,indent=1); os.replace(tmp,ADDED)
        hits[ip].append(now)
        try: fetch_icon(url,timeout=3)
        except Exception: pass
        return self.send_json(200,{"ok":True})
if __name__=="__main__":
    if "--fetch-icons" in sys.argv:
        fetch_all_icons()
    else:
        pass
        ThreadingHTTPServer(("127.0.0.1",8796),H).serve_forever()
