"""Render one project page with Playwright and print a JSON audit. Launched by web_tools.web_check.

Reads a JSON request on stdin: page, root, output, widths, click, full_page.
"""
import json
from pathlib import Path
import sys

AUDIT = r'''() => {
  const out = {};
  const vw = window.innerWidth;
  out.title = document.title;
  out.lang = document.documentElement.getAttribute('lang') || '';
  out.viewport_meta = !!document.querySelector('meta[name="viewport"]');
  const label = el => {
    const tag = el.tagName.toLowerCase();
    const id = el.id ? '#' + el.id : '';
    const cls = (typeof el.className === 'string' && el.className.trim()) ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '';
    return tag + id + cls;
  };
  const visible = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.opacity) > 0.05; };
  out.page_width = document.documentElement.scrollWidth;
  out.horizontal_overflow = out.page_width > vw + 1;
  out.overflowing = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (out.overflowing.length >= 6) break;
    const r = el.getBoundingClientRect();
    if (visible(el) && r.right > vw + 1 && getComputedStyle(el).position !== 'fixed') {
      let p = el.parentElement, clipped = false;
      while (p && p !== document.body) { const o = getComputedStyle(p).overflowX; if (o === 'hidden' || o === 'clip' || o === 'auto' || o === 'scroll') { clipped = true; break; } p = p.parentElement; }
      if (!clipped) out.overflowing.push(label(el) + ' right=' + Math.round(r.right));
    }
  }
  out.images_missing_alt = [...document.images].filter(i => !i.hasAttribute('alt')).map(i => i.getAttribute('src') || label(i)).slice(0, 8);
  out.broken_images = [...document.images].filter(i => i.complete && i.naturalWidth === 0 && (i.getAttribute('src') || '')).map(i => i.getAttribute('src')).slice(0, 8);
  const name = el => (el.getAttribute('aria-label') || el.getAttribute('title') || el.textContent || '').trim() || [...el.querySelectorAll('img[alt],svg title')].map(x => x.getAttribute('alt') || x.textContent).join('').trim();
  out.unlabelled_controls = [...document.querySelectorAll('a[href],button,[role=button]')].filter(visible).filter(el => !name(el)).map(label).slice(0, 8);
  out.inputs_without_label = [...document.querySelectorAll('input:not([type=hidden]),select,textarea')].filter(el => !(el.labels && el.labels.length) && !el.getAttribute('aria-label')).map(label).slice(0, 8);
  const small = [...document.querySelectorAll('button,[role=button],nav a,a.button,a.btn,input[type=submit]')].filter(visible).filter(el => { const r = el.getBoundingClientRect(); return r.width < 44 || r.height < 44; });
  out.small_tap_targets = small.length; out.small_tap_target_samples = small.slice(0, 5).map(el => { const r = el.getBoundingClientRect(); return label(el) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height); });
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return {r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1}; };
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const background = el => { let n = el; while (n) { const s = getComputedStyle(n); if (s.backgroundImage && s.backgroundImage !== 'none') return 'image'; const c = parse(s.backgroundColor); if (c && c.a > 0.85) return c; n = n.parentElement; } return {r: 255, g: 255, b: 255, a: 1}; };
  const low = []; let checked = 0, imageBacked = 0;
  for (const el of document.body.querySelectorAll('h1,h2,h3,h4,p,li,a,button,label,span,small,td,th,figcaption,blockquote')) {
    if (checked >= 400) break;
    if (!visible(el) || ![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
    checked++;
    const s = getComputedStyle(el); const fg = parse(s.color); const bg = background(el);
    if (!fg) continue; if (bg === 'image') { imageBacked++; continue; }
    const ratio = (Math.max(lum(fg), lum(bg)) + 0.05) / (Math.min(lum(fg), lum(bg)) + 0.05);
    const size = parseFloat(s.fontSize); const large = size >= 24 || (size >= 18.66 && parseInt(s.fontWeight) >= 700);
    if (ratio < (large ? 3 : 4.5) && fg.a > 0.5) low.push(label(el) + ' "' + el.textContent.trim().slice(0, 30) + '" ' + ratio.toFixed(2) + ':1');
  }
  out.low_contrast = low.slice(0, 8); out.low_contrast_count = low.length; out.text_on_images_unchecked = imageBacked;
  out.headings = [...document.querySelectorAll('h1,h2,h3')].slice(0, 20).map(h => h.tagName.toLowerCase() + ': ' + h.textContent.trim().replace(/\s+/g, ' ').slice(0, 60));
  out.h1_count = document.querySelectorAll('h1').length;
  out.fonts_loaded = [...new Set([...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/["']/g, '')))];
  out.body_font = getComputedStyle(document.body).fontFamily;
  const h1 = document.querySelector('h1'); out.h1_font = h1 ? getComputedStyle(h1).fontFamily + ' ' + getComputedStyle(h1).fontSize : '';
  out.reduced_motion_rule = [...document.styleSheets].some(sheet => { try { return [...sheet.cssRules].some(r => r.conditionText && r.conditionText.includes('prefers-reduced-motion')); } catch (e) { return false; } });
  out.page_height = document.documentElement.scrollHeight;
  return out;
}'''


def main():
    request = json.load(sys.stdin)
    try:
        from playwright.sync_api import sync_playwright, Error as PlaywrightError
    except ImportError:
        print(json.dumps({'ok': False, 'error': 'Playwright is not installed for this Python. Run install_web_designer.py --browser.'}))
        return
    page_path = Path(request['page']).resolve()
    root = Path(request['root']).resolve()
    output = Path(request['output']).resolve()
    if not page_path.is_relative_to(root) or not output.is_relative_to(root):
        print(json.dumps({'ok': False, 'error': 'Page and output must stay inside the project.'}))
        return
    stem = page_path.relative_to(root).as_posix().replace('/', '_').rsplit('.', 1)[0]
    report = {'ok': True, 'views': [], 'screenshots': []}
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch()
        except PlaywrightError as error:
            print(json.dumps({'ok': False, 'error': 'Chromium could not start. Run install_web_designer.py --browser. ' + str(error)[:600]}))
            return
        try:
            for width in request['widths']:
                height = 844 if width < 700 else 900
                context = browser.new_context(viewport={'width': width, 'height': height}, device_scale_factor=1,
                                              reduced_motion='no-preference', service_workers='block')
                page = context.new_page()
                console, failed = [], []
                page.on('console', lambda m: console.append(m.text[:300]) if m.type == 'error' else None)
                page.on('pageerror', lambda e: console.append(('Uncaught: ' + str(e))[:300]))
                page.on('requestfailed', lambda r: failed.append((r.url[-160:] + ' ' + str(r.failure or ''))[:220]))
                page.on('response', lambda r: failed.append(r.url[-160:] + ' HTTP ' + str(r.status)) if r.status >= 400 else None)
                page.goto(page_path.as_uri(), wait_until='load', timeout=30000)
                try:
                    page.wait_for_load_state('networkidle', timeout=6000)
                except PlaywrightError:
                    pass
                clicks = []
                for selector in request.get('click', []):
                    try:
                        page.click(selector, timeout=3000)
                        clicks.append(selector + ': clicked')
                    except PlaywrightError as error:
                        clicks.append(selector + ': ' + str(error).splitlines()[0][:160])
                page.wait_for_timeout(1200)  # let one entrance animation settle
                audit = page.evaluate(AUDIT)
                shot = output / f'{stem}-{width}.png'
                page.screenshot(path=str(shot), full_page=bool(request.get('full_page')))
                relative = shot.relative_to(root).as_posix()
                report['screenshots'].append(relative)
                report['views'].append({'width': width, 'console_errors': console[:10], 'failed_requests': failed[:10],
                                        'clicks': clicks, 'screenshot': relative, **audit})
                context.close()
        finally:
            browser.close()
    issues = []
    for view in report['views']:
        w = view['width']
        if view['console_errors']:
            issues.append(f'{w}px: {len(view["console_errors"])} console error(s)')
        if view['failed_requests']:
            issues.append(f'{w}px: {len(view["failed_requests"])} failed request(s)')
        if view['horizontal_overflow']:
            issues.append(f'{w}px: page is {view["page_width"]}px wide (horizontal scroll)')
        if view['low_contrast_count']:
            issues.append(f'{w}px: {view["low_contrast_count"]} low-contrast text element(s)')
        if w < 700 and view['small_tap_targets']:
            issues.append(f'{w}px: {view["small_tap_targets"]} tap target(s) under 44px')
    first = report['views'][0] if report['views'] else {}
    if first:
        if first['images_missing_alt']:
            issues.append(f'{len(first["images_missing_alt"])} image(s) without alt')
        if first['broken_images']:
            issues.append(f'{len(first["broken_images"])} broken image(s)')
        if first['unlabelled_controls'] or first['inputs_without_label']:
            issues.append('controls without an accessible name')
        if first['h1_count'] != 1:
            issues.append(f'{first["h1_count"]} h1 elements (use exactly one)')
        if not first['viewport_meta']:
            issues.append('missing <meta name="viewport">')
        if not first['lang']:
            issues.append('missing <html lang>')
        if not first['reduced_motion_rule']:
            issues.append('no prefers-reduced-motion rule')
    report['issues'] = issues or ['No automated issues found. Still look at the screenshots for visual quality.']
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
