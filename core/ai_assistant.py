# AI Assistant v2.0
import os,struct

MAGIC_PREFIXES={
    0x89504e47:"image/png",
    0xffd8ff:"image/jpeg",
    0x47494638:"image/gif",
    0x424d:"image/bmp",
    0x52494646:"image/webp",
    0x1f8b:"archive/gzip",
    0x504b0304:"archive/zip",
    0x52617221:"archive/rar",
    0x377a:"archive/7z",
    0x25504446:"application/pdf",
    0x4d5a:"executable/windows",
    0x7f454c46:"executable/linux",
    0x3c3f786d:"text/xml",
    0x7b0a:"text/json",
    0x494433:"audio/mp3",
    0x4f676773:"audio/ogg",
    0x89464c41:"audio/flac",
    0x52494646:"audio/wav",
}

FORMAT_DB={
    "archive":[".zip",".rar",".7z",".tar",".gz",".bz2",".xz",".tgz",".iso",".cab",".arj",".deb",".pkg",".rpm",".squashfs",".apk",".war",".jar",".epub",".cbz",".cbr",".lzh",".lha",".z",".zst",".lrz",".xap",".pet",".dmg",".img",".bin",".ccd",".nrg",".mds",".mdf",".pdi",".cdi",".vhd",".vhdx",".vmdk",".vdi",".qcow",".qcow2",".raw",".daa",".ewf",".e01",".e02",".e03",".001",".s01",".pcd",".pc2"],
    "exe":[".exe",".msi",".bat",".cmd",".com",".pif",".scr",".vbs",".vbe",".js",".jse",".ws",".wsf",".wsh",".ps1",".ps1xml",".ps2",".ps2xml",".psc1",".psc2",".app",".dll",".so",".dylib",".ax",".cpl",".msc",".inf",".reg",".ico",".cur",".ani"],
    "image":[".png",".jpg",".jpeg",".gif",".bmp",".webp",".svg",".tiff",".tif",".ico",".avif",".heic",".heif",".jxl",".jfif",".pjp",".pjpeg",".psd",".psb",".ai",".raf",".raw",".dng",".nef",".cr2",".cr3",".crw",".arw",".sr2",".srw",".rw2",".x3f",".pef",".ptx",".cap",".erf",".k25",".kdc",".mef",".mos",".mrw",".nrw",".r3d",".rwl",".srf",".tga",".pcx",".xpm",".jng",".pnm",".pgm",".ppm",".pbm",".fits",".fpx",".sgi",".rgb",".rgba",".cin",".orf",".ia",".pxn",".nav",".kfx",".kth",".bw",".wpd",".wpg",".gbr"],
    "text":[".txt",".log",".csv",".md",".rst",".ini",".cfg",".conf",".env",".json",".xml",".yaml",".yml",".toml",".sql",".html",".htm",".css",".scss",".py",".js",".ts",".jsx",".tsx",".java",".c",".cpp",".h",".hpp",".cs",".go",".rs",".rb",".php",".sh",".dockerfile",".makefile",".properties",".gradle",".kt",".swift",".r",".m",".pl",".pm",".lua",".hs",".clj",".ex",".exs",".erl",".hrl",".v",".vhd",".vhdl",".asm",".s",".elf",".cof"],
    "doc":[".docx",".doc",".odt",".rtf",".pdf",".tex",".latex",".wpd",".wps",".lwp",".stw",".sxw",".ott",".fodt",".wks",".123",".qpw",".xlr",".dif",".slk",".xls",".xlsx",".ods",".fods"],
    "audio":[".mp3",".wav",".ogg",".flac",".aac",".wma",".m4a",".opus",".aiff",".ape",".mid",".midi",".rm",".voc",".aif",".au",".gsm",".adts",".adt",".tta",".spx",".ac3",".dts",".mp2",".amr",".3ga",".wv",".pcm"],
    "video":[".mp4",".avi",".mkv",".mov",".wmv",".flv",".webm",".m4v",".mpeg",".mpg",".3gp",".3g2",".ts",".mts",".m2ts",".vob",".ogv",".dv",".f4v",".f4p",".swf",".rm",".rmvb",".asf",".m4b",".imov"],
    "config":[".yaml",".yml",".toml",".json",".xml",".properties",".cfg",".conf",".ini"],
    "database":[".sqlite",".db",".mdb",".sql",".dump",".bak",".backup"],
    "bittorrent":[".torrent",".meta4",".met"],
    "subtitle":[".srt",".ass",".ssa",".vtt",".sub",".idx",".stl",".pgs",".mpl2",".usf",".dks",".jss",".dfxp",".rt",".tmv",".smi",".txt",".psb",".pjs",".dvs",".lrc",".chapters"],
    "playlist":[".m3u",".m3u8",".pls",".xspf",".wpl",".zpl",".jsp",".cpl",".m3u8",".pjs",".m3u",".pls",".xspf",".vpls",".smil",".ram",".ra",".rm",".rmm",".rmp",".rmi",".rmpj",".rmpx",".rmpy",".rmpz",".rmpz",".smil",".smi",".sdp",".sdpj",".sdpx",".sdpy",".sdq",".sdra",".sds",".sdt",".sdu",".sdv",".sdw",".sdx",".sdy",".sdz"],
}

class OfflineAI:
    def __init__(self):
        self.ext_map={};
        for cat,exts in FORMAT_DB.items():
            for e in exts: self.ext_map[e]=cat
        self._extra();
    def _extra(self):
        for e,cat in {".torrent":"bittorrent",".nfo":"nfo",".sfv":"sfv",".m3u":"playlist",".m3u8":"playlist",".srt":"subtitle",".ass":"subtitle",".vtt":"subtitle",".sql":"database",".sqlite":"database",".db":"database"}.items():
            if e not in self.ext_map: self.ext_map[e]=cat

    def analyze_file(self, path):
        import os as _os
        r={"path":path,"type":"unknown","category":"unknown","size":0,"recommendation":"","can_convert":False,"validation":""}
        try:
            r["size"]=_os.path.getsize(path)
            _,ext=_os.path.splitext(path);ext=ext.lower()
            cat=self.ext_map.get(ext,"unknown")
            r["category"]=cat;r["type"]=ext.lstrip(".") or "unknown"
            mb=self._magic(path)
            if mb:
                r["magic_type"]=mb
                if cat=="unknown":r["category"]=mb.split("/")[0]
            r["validation"]=self._validate(path,cat)
            r["recommendation"]=self._rec(path,cat,r)
            r["can_convert"]=self._can_convert(cat,path)
        except Exception as e: r["error"]=str(e)
        return r

    def _magic(self, path):
        try:
            with open(path,"rb") as f: h=f.read(16)
            if not h: return None
            v=int.from_bytes(h[:4],"big")
            for p,m in MAGIC_PREFIXES.items():
                if v==p: return m
            return None
        except: return None

    def _validate(self, path, cat):
        issues=[]
        try:
            data=open(path,"rb").read(1024)
            if not data: issues.append("Файл пуст"); return "; ".join(issues) if issues else "OK"
            nulls=data.count(0);
            if cat not in ["archive","exe","image","video","audio","disk_image"]:
                if nulls>len(data)*0.1: issues.append("Бинарный - не текст")
            if cat=="archive" and path.lower().endswith(".zip"):
                try:
                    import zipfile
                    zipfile.ZipFile(path).testzip()
                except Exception as e: issues.append("Архив повреждён")
            return "; ".join(issues) if issues else "OK"
        except Exception as e: return "Ошибка: "+str(e)

    def _rec(self, path, cat, r):
        mb=r.get("size",0)/1024/1024
        recs={"archive":"Можно распаковать или в EXE","exe":"Выполнимый - запустить или встроить","image":"Изображение - открыть или конверт.","video":"Видео - открыть или конверт.","audio":"Аудио - открыть или конверт.","text":"Текст - открыть","code":"Код - открыть в редакторе","doc":"Документ - открыть или в PDF","disk_image":"Образ - смонтировать или извлечь"};
        rec=recs.get(cat,"Категория: "+cat)
        if mb>100: rec+=" (Большой - нужен лаунчер)"
        elif mb>2: rec+=" (Можно в EXE)"
        return rec

    def _can_convert(self, cat, path):
        if cat in ["archive","exe","image","text","code","doc","disk_image"]:
            try:
                s=open(path,"rb").read(1).__len__();
                return s<500*1024*1024
            except: pass
        return False

    def quick_inspect(self, path):
        import os as _os
        try:
            s=_os.path.getsize(path)
            _,ext=_os.path.splitext(path)
            return {"name":_os.path.basename(path),"ext":ext,"size":s,"mb":round(s/1024/1024,2),"cat":self.ext_map.get(ext.lower(),"unknown")}
        except Exception as e: return {"error":str(e)}


# Ленивая загрузка — создаётся только при первом вызове
_ai_instance = None
def get_ai():
    global _ai_instance
    if _ai_instance is None:
        _ai_instance = OfflineAI()
    return _ai_instance
