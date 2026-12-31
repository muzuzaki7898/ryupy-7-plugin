init -1000 python:
    # Paksa layout PC agar tampilan game sesuai versi desktop
    for _v in ("small", "phone", "mobile", "touch"):
        if _v in config.variants:
            config.variants.remove(_v)
    for _v in ("pc", "large"):
        if _v not in config.variants:
            config.variants.insert(0, _v)

init 999 python:
    import json, os, re
    try:
        import http.client as httplib
        from urllib.parse import urlencode
    except ImportError:
        import httplib
        from urllib import urlencode

    AT_ENABLED = os.environ.get("PLUGIN_AT_ENABLED", "1") == "1"
    AT_TARGET = os.environ.get("PLUGIN_AT_LANG", "id")

    if AT_ENABLED:
        config.say_menu_text_filter = at_filter
    AT_CODE = re.compile(r"(\{\{|\[\[|\{[^}]*\}|\[[^\]]*\]|\n)")
    AT_CACHE_FILE = os.path.join(config.gamedir, "at_cache.json")

    # Load cache dari penyimpanan biar teks lama instan
    at_cache = {}
    if os.path.isfile(AT_CACHE_FILE):
        try:
            with open(AT_CACHE_FILE, "r", encoding="utf-8") as _f:
                at_cache = json.load(_f)
        except Exception:
            at_cache = {}

    at_previous = config.say_menu_text_filter
    _at_conn = None

    def _at_save_cache():
        try:
            with open(AT_CACHE_FILE, "w", encoding="utf-8") as _f:
                json.dump(at_cache, _f, ensure_ascii=False)
        except Exception:
            pass

    def _at_request(text):
        global _at_conn
        query = urlencode({
            "client": "gtx", "sl": "auto", "tl": AT_TARGET,
            "dt": "t", "q": text
        })
        path = "/translate_a/single?" + query
        headers = {"User-Agent": "Mozilla/5.0", "Connection": "keep-alive"}

        for _ in range(2):
            try:
                if _at_conn is None:
                    _at_conn = httplib.HTTPSConnection("translate.googleapis.com", timeout=3)
                _at_conn.request("GET", path, headers=headers)
                resp = _at_conn.getresponse()
                raw = resp.read()
                if resp.status == 200:
                    data = json.loads(raw.decode("utf-8"))
                    return u"".join(part[0] for part in data[0] if part[0])
            except Exception:
                try:
                    if _at_conn:
                        _at_conn.close()
                except Exception:
                    pass
                _at_conn = None
        return text

    def at_filter(text):
        if at_previous:
            text = at_previous(text)
        if not text or not text.strip():
            return text
        if text in at_cache:
            return at_cache[text]

        try:
            # Ganti tag {..} dan [..] dengan placeholder supaya cukup 1 request per baris
            tags = []
            def _mask(m):
                tags.append(m.group(0))
                return "@@%d@@" % (len(tags) - 1)

            masked = AT_CODE.sub(_mask, text)
            translated = _at_request(masked)
            translated = translated.replace("{", "{{").replace("[", "[[")

            for i, tag in enumerate(tags):
                translated = translated.replace("@@%d@@" % i, tag)
                translated = translated.replace("@@ %d @@" % i, tag)

            at_cache[text] = translated
            _at_save_cache()
            return translated
        except Exception:
            return text

    config.say_menu_text_filter = at_filter
