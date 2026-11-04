# 添加一篇随想

这是现有 GitHub Pages 主页中的独立静态页面，无需安装依赖或运行构建。

1. 把长图放进 `files/blog/`，使用简短的英文文件名。保留原图，方便读者打开、缩放。
2. 复制 `blog/when-happiness-is-no-longer-scarce.html`，修改文件名、标题、简介、日期、序号和图片路径；在 `english-reading-content` 中填写完整英文译文，在 `data-language="zh"` 容器中放中文长图。保留「仅代表个人观点」的说明，按文章实际情况调整 AI 整理说明。
3. 在 `blog.html` 的 `journal-entries` 中复制一个 `journal-entry`，填写标题、日期、简介和链接，新文章放在前面；同步修改「共 01 篇」。不要添加未发布的占位文章。
4. 在 `sitemap.xml` 添加文章 URL。

长图可直接用一个 `<img>`，写上真实 `width`、`height`。特别长的图建议无损分段、连续排版；每段保留真实尺寸，首段正常加载，后续段加 `loading="lazy"`。首篇已分成 9 段 WebP，总尺寸与原图一致。WebP 单边最长 16383 像素，不能直接编码本篇 33319 像素的完整长图。

Blog 首次访问默认英文，EN / 中文按钮切换界面和正文，并记住选择。也可以用 `?lang=en` 或 `?lang=zh` 直接打开指定语言；显式 URL 参数优先于保存的选择。首次访问不会根据浏览器语言切换为中文。

普通界面文案使用 `data-en` / `data-zh` 属性，元素内默认写英文。需要保留图标、换行或其他结构时，只给内部文字 `<span>` 添加翻译属性。属性翻译另加 `data-translate-attr="aria-label"`（或 `content` 等）；指向 Blog 索引和文章的链接加 `data-blog-link`，切换后的语言会随链接传递。正文两种版本用 `data-language="en"` / `data-language="zh"` 区分。

`styles/blog.css` 控制 Blog 页面样式；`scripts/blog-language.js` 提供语言切换；`scripts/blog.js` 提供阅读进度、英文文字放大和中文长图放大。不依赖 JavaScript 也能浏览默认英文索引、阅读完整英文译文和打开中文原图。现有 `website_generate.py` 不会覆盖这两个 Blog 页面，主页导航来源 `data/template/template.html` 已加入 Blog。

在仓库根目录运行 `python3 -m http.server 8765`，访问 `http://127.0.0.1:8765/blog.html` 预览。

## 访问统计

全站使用现有的 Google Analytics 4 数据流 `Personal Website - GA4`（衡量 ID：`G-CJT7D0G8Z1`）。普通页面的统计代码来自 `data/template/template.html`；Blog 首页和文章页在 `<head>` 中使用相同的 Google tag。复制文章时保留这段代码，不要再额外添加一次统计脚本或手动上报 `page_view`。

在 [Google Analytics](https://analytics.google.com/analytics/web/#/a162763877p365259832/reports/intelligenthome) 中选择 `Personal Website - GA4`，打开「报告 → 互动 → 网页和屏幕」（Reports → Engagement → Pages and screens）。使用网页路径查看每篇文章，筛选 `/blog/` 查看文章，或 `/blog.html` 查看 Blog 首页；「浏览次数」（Views）是访问次数，「活跃用户」（Active users）用于估算读者人数。标准报告需要等待数据处理，也可以先用「实时」（Realtime）报告验证访问是否收到。代码需发布到 GitHub Pages 后才会开始记录 Blog 的线上访问。
