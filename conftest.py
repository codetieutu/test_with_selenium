import os
import re
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from config import SCREENSHOT_DIR, is_headless


def pytest_addoption(parser):
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Chạy Chrome ở chế độ headless (không mở cửa sổ trình duyệt).",
    )


@pytest.fixture
def driver(request):
    headless = request.config.getoption("--headless") or is_headless()
    if headless:
        os.environ["HEADLESS"] = "1"

    options = Options()
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")

    d = webdriver.Chrome(options=options)
    if not headless:
        d.maximize_window()
    yield d
    d.quit()


def pytest_html_report_title(report):
    report.title = "Báo cáo Kiểm thử Tự động Selenium - Checkout & Giỏ hàng"


def pytest_html_results_summary(prefix, summary, postfix, session):
    chart_html = """
    <div id="custom-pie-summary" style="display:flex;align-items:center;gap:24px;flex-wrap:wrap;background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:16px 22px;margin:14px 0;color:#1e293b;font-family:system-ui,-apple-system,sans-serif;">
      <div id="pie-chart-container" style="flex-shrink:0;"></div>
      <div id="pie-chart-legend" style="font-size:13px;line-height:1.8;"></div>
    </div>
    <script>
      (function () {
        function renderPieChart() {
          var getCount = function (cls) {
            var el = document.querySelector('.filters span.' + cls);
            if (!el) return 0;
            var m = el.textContent.trim().match(/^(\\d+)/);
            return m ? parseInt(m[1], 10) : 0;
          };
          var passed = getCount('passed');
          var failed = getCount('failed') + getCount('error') + getCount('xpassed');
          var skipped = getCount('skipped') + getCount('xfailed');
          var total = passed + failed + skipped;

          var container = document.getElementById('pie-chart-container');
          var legend = document.getElementById('pie-chart-legend');
          if (!container || !legend) return;

          var size = 140, r = 54, cx = 70, cy = 70;
          var slices = [
            { label: 'Pass', value: passed, color: '#22c55e' },
            { label: 'Fail / Error', value: failed, color: '#ef4444' },
            { label: 'Skip', value: skipped, color: '#f59e0b' }
          ].filter(function (s) { return s.value > 0; });

          var svgParts = ['<svg width="' + size + '" height="' + size + '" viewBox="0 0 ' + size + ' ' + size + '">'];
          if (total === 0) {
            svgParts.push('<circle cx="' + cx + '" cy="' + cy + '" r="' + r + '" fill="#cbd5e1" />');
          } else if (slices.length === 1) {
            svgParts.push('<circle cx="' + cx + '" cy="' + cy + '" r="' + r + '" fill="' + slices[0].color + '" />');
          } else {
            var startAngle = -Math.PI / 2;
            slices.forEach(function (s) {
              var angle = (s.value / total) * Math.PI * 2;
              var endAngle = startAngle + angle;
              var x1 = cx + r * Math.cos(startAngle);
              var y1 = cy + r * Math.sin(startAngle);
              var x2 = cx + r * Math.cos(endAngle);
              var y2 = cy + r * Math.sin(endAngle);
              var largeArc = angle > Math.PI ? 1 : 0;
              var d = 'M ' + cx + ' ' + cy + ' L ' + x1 + ' ' + y1 + ' A ' + r + ' ' + r + ' 0 ' + largeArc + ' 1 ' + x2 + ' ' + y2 + ' Z';
              svgParts.push('<path d="' + d + '" fill="' + s.color + '" stroke="#ffffff" stroke-width="2" />');
              startAngle = endAngle;
            });
          }
          var passPct = total > 0 ? ((passed / total) * 100).toFixed(1) : '0.0';
          svgParts.push('<circle cx="' + cx + '" cy="' + cy + '" r="32" fill="#ffffff" />');
          svgParts.push('<text x="' + cx + '" y="' + (cy + 5) + '" text-anchor="middle" font-size="14" font-weight="700" fill="#0f172a">' + passPct + '%</text>');
          svgParts.push('</svg>');
          container.innerHTML = svgParts.join('');

          legend.innerHTML =
            '<div style="font-size:15px;font-weight:700;margin-bottom:6px;color:#0f172a;">Tỷ lệ Pass / Fail (Tổng: ' + total + ' test case)</div>' +
            '<div><span style="display:inline-block;width:11px;height:11px;border-radius:3px;background:#22c55e;margin-right:8px;"></span><strong>Passed:</strong> ' + passed + ' (' + passPct + '%)</div>' +
            '<div><span style="display:inline-block;width:11px;height:11px;border-radius:3px;background:#ef4444;margin-right:8px;"></span><strong>Failed / Error:</strong> ' + failed + '</div>' +
            '<div><span style="display:inline-block;width:11px;height:11px;border-radius:3px;background:#f59e0b;margin-right:8px;"></span><strong>Skipped:</strong> ' + skipped + '</div>';
        }
        if (document.readyState === 'loading') {
          document.addEventListener('DOMContentLoaded', renderPieChart);
        } else {
          renderPieChart();
        }
      })();
    </script>
    """
    summary.append(chart_html)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when in ("setup", "call") and rep.failed:
        drv = item.funcargs.get("driver")
        if drv:
            SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
            safe_name = re.sub(r"[^\w.-]", "_", item.name)
            screenshot_path = SCREENSHOT_DIR / f"fail_{safe_name}.png"
            drv.save_screenshot(str(screenshot_path))

            pytest_html = item.config.pluginmanager.getplugin("html")
            if pytest_html:
                from pytest_html import extras

                rep_extras = getattr(rep, "extras", [])
                rep_extras.append(
                    extras.png(
                        drv.get_screenshot_as_base64(),
                        name=f"Failure Screenshot ({item.name})",
                    )
                )
                rep.extras = rep_extras
