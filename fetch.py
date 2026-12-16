"""Collect the source code of the FFmpeg 9.0.2 'full' build we ship (Gyan Doshi, 17 Sep 2026, commit 946fcce07b).
Versions come from engine/ffmpeg/README-build.txt; MSYS2 packages = newest one published up to the build day.
Run: py -3.12 fetch.py   -> src/, manifest.json, missing list on screen. Safe to run again."""
import concurrent.futures as cf, hashlib, json, os, re, subprocess, sys, urllib.parse, datetime
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(H,'src'); os.makedirs(D,exist_ok=True)
CUT='2026-09-19' # the release files were made on 19 Sep 2026
gh=lambda r,*refs:[f'https://codeload.github.com/{r}/tar.gz/{x}' for x in refs]
gl=lambda h,r,*refs:[f'https://{h}/{r}/-/archive/{x}/{r.split("/")[-1]}-{x}.tar.gz' for x in refs]
vl='code.videolan.org'; sf=lambda p:[f'https://downloads.sourceforge.net/project/{p}']
G={
'ffmpeg-946fcce07b':gh('FFmpeg/FFmpeg','946fcce07b6dcd0331c8cc609192aeff5e1924f8'),
'AMF-headers-1.5.2':['https://github.com/GPUOpen-LibrariesAndSDKs/AMF/releases/download/v1.5.2/AMF-headers-v1.5.2.tar.gz','https://github.com/GPUOpen-LibrariesAndSDKs/AMF/releases/download/v1.5.2/AMF-headers.tar.gz'],
'aom-023743a7d7':['https://aomedia.googlesource.com/aom/+archive/023743a7d7.tar.gz'],
'aribb24-5e9be27':gh('nkoriyama/aribb24','5e9be27'),
'libaribcaption-1.1.2':gh('xqq/libaribcaption','v1.1.2','1.1.2'),
'AviSynthPlus-5c82777b':gh('AviSynth/AviSynthPlus','5c82777b'),
'libbs2b-3.1.0':sf('bs2b/libbs2b/3.1.0/libbs2b-3.1.0.tar.gz'),
'chromaprint-1.6.1':gh('acoustid/chromaprint','v1.6.1','refs/tags/v1.6.1'),
'codec2-310777b1':gh('drowe67/codec2','310777b1'),
'glslang-16.6.0':gh('KhronosGroup/glslang','16.6.0'),
'dav1d-a34e0685':gl(vl,'videolan/dav1d','a34e0685'),
'davs2-b41cf11':gh('pkuvcl/davs2','b41cf11'),
'libdvdnav-8147ccd':gl(vl,'videolan/libdvdnav','8147ccd'),
'libdvdread-0f30df5':gl(vl,'videolan/libdvdread','0f30df5'),
'nv-codec-headers-eddcea9':gh('FFmpeg/nv-codec-headers','eddcea9'),
'flite-6c9f20d':gh('festvox/flite','6c9f20d'),
'freetype-2.14.3':gh('freetype/freetype','VER-2-14-3'),
'frei0r-5585a36':gh('dyne/frei0r','5585a36'),
'fribidi-c928e4c':gh('fribidi/fribidi','c928e4c'),
'gsm-1.0.24':['https://www.quut.com/gsm/gsm-1.0.24.tar.gz'],
'harfbuzz-64e2b532':gh('harfbuzz/harfbuzz','64e2b532'),
'ladspa-sdk-1.17':['https://www.ladspa.org/download/ladspa_sdk_1.17.tgz'],
'lame-3.100':sf('lame/lame/3.100/lame-3.100.tar.gz'),
'liblc3-1.1.3':gh('google/liblc3','v1.1.3'),
'lcms2-2.16':gh('mm2/Little-CMS','lcms2.16'),
'lensfun-12f5976c':gh('lensfun/lensfun','12f5976c'),
'libass-b2fe9d8':gh('libass/libass','b2fe9d8'),
'libbluray-1.5.1':gl(vl,'videolan/libbluray','1.5.1'),
'libcaca-0.99.beta20':gh('cacalabs/libcaca','v0.99.beta20'),
'libcdio-paranoia-10.2':['https://ftp.gnu.org/gnu/libcdio/libcdio-paranoia-10.2+2.0.2.tar.bz2'],
'libgme-0.6.6':gh('libgme/game-music-emu','0.6.6','v0.6.6'),
'libilbc-6adb26d4a4':gh('TimothyGu/libilbc','6adb26d4a4'),
'libjxl-0754c260':gh('libjxl/libjxl','0754c260'),
'libmodplug-0.8.9.0':sf('modplug-xmms/libmodplug/0.8.9.0/libmodplug-0.8.9.0.tar.gz'),
'opencore-amr-0.1.6':sf('opencore-amr/opencore-amr/opencore-amr-0.1.6.tar.gz'),
'vo-amrwbenc-0.1.3':sf('opencore-amr/vo-amrwbenc/vo-amrwbenc-0.1.3.tar.gz'),
'x265-116b875':gh('Multicorewareinc/x265','116b87573ed0cec20b75ccacd5641bf06f6e57bd'),
'libplacebo-3330a51':gh('haasn/libplacebo','3330a51')+gl(vl,'videolan/libplacebo','3330a51'),
'soxr-0.1.3':sf('soxr/soxr-0.1.3-Source.tar.xz'),
'libssh-0.12.2':['https://www.libssh.org/files/0.12/libssh-0.12.2.tar.xz'],
'libtheora-1.2.0':gh('xiph/theora','v1.2.0'),
'libwebp-1f34635':gh('webmproject/libwebp','1f34635'),
'openal-soft-7532541':gh('kcat/openal-soft','7532541'),
'openapv-a5312e4':gh('AcademySoftwareFoundation/openapv','a5312e4'),
'openjpeg-2.5.4':gh('uclouvain/openjpeg','v2.5.4'),
'openmpt-6c0a06bc':gh('OpenMPT/openmpt','6c0a06bc'),
'opus-503d81b1':gh('xiph/opus','503d81b1'),
'qrencode-4.1.1':gh('fukuchi/libqrencode','v4.1.1'),
'quirc-1.2':gh('dlbeer/quirc','v1.2'),
'rav1e-31435de':gh('xiph/rav1e','31435de'),
'librist-0.2.20':gl(vl,'rist/librist','v0.2.20'),
'rubberband-4.0.0':gh('breakfastquay/rubberband','v4.0.0'),
'SDL2-b90ac9502':gh('libsdl-org/SDL','b90ac9502'),
'shine-3.1.1':gh('toots/shine','3.1.1'),
'snappy-1.2.2':gh('google/snappy','1.2.2'),
'speex-0589522':gh('xiph/speex','0589522')+gl('gitlab.xiph.org','xiph/speex','0589522'),
'srt-cae8f62':gh('Haivision/srt','cae8f62'),
'SVT-AV1-0c1c4deca':gl('gitlab.com','AOMediaCodec/SVT-AV1','0c1c4deca'),
'SVT-JPEG-XS-43cc4b4':gh('OpenVisualCloud/SVT-JPEG-XS','43cc4b4'),
'twolame-0.4.0':gh('njh/twolame','0.4.0'),
'uavs3d-1.2':gh('uavs3/uavs3d','v1.2','1.2'),
'vid.stab-e2445c4':gh('georgmartius/vid.stab','e2445c4'),
'vmaf-f85a8536':gh('Netflix/vmaf','f85a8536'),
'vorbis-1b75110b':gh('xiph/vorbis','1b75110b')+gl('gitlab.xiph.org','xiph/vorbis','1b75110b'),
'libvpl-2.17':gh('intel/libvpl','v2.17.0','v2.17'),
'libvpx-d2413e2ca':gh('webmproject/libvpx','d2413e2ca'),
'vulkan-loader-bde79ad2':gh('KhronosGroup/Vulkan-Loader','bde79ad2'),
'vvenc-8370641':gh('fraunhoferhhi/vvenc','8370641'),
'whisper.cpp-1.9.4':gh('ggml-org/whisper.cpp','v1.9.4'),
'x264-0480cb0':gl(vl,'videolan/x264','0480cb0')+gh('mirror/x264','0480cb0'),
'xavs2-1.4':gh('pkuvcl/xavs2','1.4','v1.4'),
'xevd-0.7.0':gh('mpeg5/xevd','v0.7.0'),'xeve-0.7.0':gh('mpeg5/xeve','v0.7.0'),
'xvid-1.3.7':['https://downloads.xvid.com/downloads/xvidcore-1.3.7.tar.gz'],
'zeromq-4.3.5':gh('zeromq/libzmq','v4.3.5'),
'zimg-67e0603':gh('sekrit-twc/zimg','67e0603'),
'zvbi-0.2.45':gh('zapping-vbi/zvbi','v0.2.45'),
}
# These keep code in git submodules (or have no tarball): cloned at the exact commit, nested parts included.
GIT={'cairo-1.18.5-git':('https://gitlab.freedesktop.org/cairo/cairo.git','DATE'), # development version, no release file
'libplacebo-3330a51':('https://github.com/haasn/libplacebo','3330a51'),'libjxl-0754c260':('https://github.com/libjxl/libjxl','0754c260'),
'zimg-67e0603':('https://github.com/sekrit-twc/zimg','67e0603'),'libbluray-1.5.1':('https://code.videolan.org/videolan/libbluray.git','1.5.1'),
'libilbc-6adb26d4a4':('https://github.com/TimothyGu/libilbc','6adb26d4a4'),'libva-2.25.0pre':('https://github.com/intel/libva','DATE')}
M='gnutls nettle gmp libxml2 fontconfig libiconv xz bzip2 zlib expat libpng brotli libunistring libidn2 libtasn1 p11-kit zstd pixman libmysofa shaderc spirv-cross spirv-tools libcdio libffi openssl libogg fftw opencl-icd opencl-headers graphite2 libsndfile libsamplerate highway'.split()
PIN={'zlib':'1.3.1','nettle':'4.0','gnutls':'3.8.13','expat':'2.8.4','bzip2':'1.0.8'}
def curl(u,o): return subprocess.run(['curl','-sSfL','--retry','3','--connect-timeout','30','-o',o,u],capture_output=True,text=True)
def msys():
    t=subprocess.run(['curl','-sL','https://repo.msys2.org/mingw/sources/'],capture_output=True,text=True,encoding='utf8').stdout
    al={'glslang':'glslang','crt':'crt-git','headers':'headers-git','winpthreads':'winpthreads-git'}
    rows=re.findall(r'href="([^"]+\.src\.tar\.(?:zst|gz))"[^\n]*?(\d\d-\w{3}-\d{4}|\d{4}-\d\d-\d\d)',t); out={}
    for m in M:
        n=al.get(m,m); best=None
        for f,d in rows:
            f=urllib.parse.unquote(f); x=re.match(r'mingw-w64-'+re.escape(n)+r'-(\d[^/]*?)-(\d+)\.src',f)
            if not x: continue
            dd=d if d[4]=='-' else datetime.datetime.strptime(d,'%d-%b-%Y').strftime('%Y-%m-%d')
            if dd>CUT or (m in PIN and x[1]!=PIN[m]): continue
            if not best or dd>=best[0]: best=(dd,f)
        if best: out['msys2 '+m]=(['https://repo.msys2.org/mingw/sources/'+urllib.parse.quote(best[1])],best[1],best[0])
        else: print('NO MSYS2 PACKAGE',m)
    return out
def clone(n,u,ref):
    f=n+'.tar.gz';p=os.path.join(D,f);w=os.path.join(H,'tmp',n)
    run=lambda *a:subprocess.run(a,capture_output=True,text=True)
    if not(os.path.exists(p) and os.path.exists(p+'.git')):
        run('git','clone','-q',u,w)
        if ref=='DATE': ref=run('git','-C',w,'rev-list','-1','--before='+CUT,'HEAD').stdout.strip()
        c=run('git','-C',w,'checkout','-q',ref)
        if c.returncode: return n,dict(error=c.stderr[-90:],tried=[u])
        c=run('git','-C',w,'submodule','update','--init','--recursive','--depth','1')
        if c.returncode: return n,dict(error=c.stderr[-200:],tried=[u])
        sha=run('git','-C',w,'rev-parse','HEAD').stdout.strip()
        import tarfile
        with tarfile.open(p,'w:gz') as t: t.add(w,n,filter=lambda i:None if os.path.basename(i.name)=='.git' else i)
        open(p+'.git','w').write(sha)
    return n,dict(file=f,url=u+' commit '+open(p+'.git').read(),size=os.path.getsize(p),sha256=hashlib.sha256(open(p,'rb').read()).hexdigest(),published='')
def ok(p):
    b=open(p,'rb').read(6); return os.path.getsize(p)>3000 and (b[:2]==b'\x1f\x8b' or b[:3]==b'BZh' or b[:5]==b'\xfd7zXZ' or b[:4]==b'(\xb5/\xfd')
def get(n,urls,fn=None,date=''):
    err=''
    for u in urls:
        f=fn or n+('.tar.xz' if u.endswith('.xz') else '.tar.bz2' if u.endswith('.bz2') else '.tar.gz'); p=os.path.join(D,f)
        if not(os.path.exists(p) and ok(p)):
            r=curl(u,p+'.part'); err=r.stderr.strip()[-90:]
            if r.returncode or not ok(p+'.part'):
                if os.path.exists(p+'.part'): os.remove(p+'.part')
                continue
            os.replace(p+'.part',p)
        return n,dict(file=f,url=u,size=os.path.getsize(p),sha256=hashlib.sha256(open(p,'rb').read()).hexdigest(),published=date)
    return n,dict(error=err or 'not an archive',tried=urls)
jobs=[(n,u) for n,u in G.items()]+[(n,*v) for n,v in msys().items()]
res={}
with cf.ThreadPoolExecutor(6) as ex:
    for n,r in ex.map(lambda a:get(*a),[j for j in jobs if j[0] not in GIT]): res[n]=r
    for n,r in ex.map(lambda a:clone(a[0],*a[1]),GIT.items()): res[n]=r
json.dump(res,open(os.path.join(H,'manifest.json'),'w'),indent=1)
bad={k:v for k,v in res.items() if 'error' in v}
print('OK',len(res)-len(bad),'MB',sum(v.get('size',0) for v in res.values())//10**6)
for k,v in bad.items(): print('MISSING',k,v['error'])
