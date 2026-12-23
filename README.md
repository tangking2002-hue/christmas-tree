# 🎄 Christmas Tree · 3D 圣诞祝福网页

一个用 **Three.js** 打造的电影感 3D 交互式圣诞树网页：深蓝雪夜、墨绿枝叶、香槟金灯串与圣诞红装饰球，点击树顶的金色五角星，灯串会自下而上亮起，并浮现写给朋友的圣诞祝福。

**在线预览：** https://tangking2002-hue.github.io/christmas-tree/

![电脑端预览](preview-desktop.png)
![手机竖屏预览](preview-mobile.png)

## 怎么玩

- 点击树顶的金色五角星（或底部「点亮树顶的星星」）：灯串由下而上依次亮起，洒落金色粒子，随后祝福信纸缓缓浮现
- 鼠标拖动 / 单指滑动：旋转视角；滚轮 / 双指缩放：拉近拉远
- 点亮后再点一次星星：再落一场金色粒子雨
- 右上角「重播」：重新播放点灯动画

页面同时适配电脑、平板以及手机竖屏 / 横屏浏览。

## 自定义朋友昵称与祝福语

打开 `index.html`，在文件顶部找到 `window.CHRISTMAS_CONFIG`，修改后保存、刷新即可：

```js
window.CHRISTMAS_CONFIG = {
  friendName: '亲爱的朋友',              // 朋友昵称，显示在信纸顶部 TO · 后面
  titleEn: 'Merry Christmas',           // 英文标题
  titleCn: '圣诞快乐！',                 // 中文标题
  messageLines: [                       // 祝福语，每一项是一段；最后一段会变成香槟金
    '谢谢你陪我把平凡的日子过得这么有趣。',
    '希望新的一年，你有越来越多值得开心的小事，',
    '也有一直做自己的勇气。',
    '明年也一起玩吧！',
  ],
  signOff: '—— 你的好朋友',              // 落款，留空则不显示
};
```

## 配套 Skill：`christmas-tree-page`

仓库里的 [`skill/christmas-tree-page`](skill/christmas-tree-page) 目录打包了同款「圣诞树祝福网页生成器」Skill：输入朋友昵称和祝福语，就能生成一份新的个性化 `index.html`，不用手工改模板。

- `SKILL.md`：Skill 说明与使用流程
- `scripts/build_page.py`：把昵称、祝福语安全写入模板的生成脚本
- `assets/index.template.html`：带 `CHRISTMAS_CONFIG_START / END` 标记的完整网页模板

用法示例：

```bash
python skill/christmas-tree-page/scripts/build_page.py --name "小满" --message "谢谢你陪我把平凡的日子过得这么有趣。" "希望新的一年，你有越来越多值得开心的小事。" "明年也一起玩吧！" --out index.html
```

更多参数（`--sign`、`--no-sign`、`--message-file`、`--title-en`、`--title-cn`）见 `SKILL.md`。把 `skill/christmas-tree-page` 整个文件夹放进 Agent 的 `workspace/.user_skills/` 目录，即可作为 Skill 加载使用。

## 技术说明

- 单文件 HTML，无需安装依赖或构建，浏览器打开即可运行（首次需联网加载 Three.js 与字体）
- Three.js 固定版本 `0.160.0`（jsDelivr CDN）
- 树、灯串、装饰球、礼盒、雪地、飘雪、星星与金色粒子全部由代码程序化生成，不依赖外部图片或视频
- GitHub Pages 直接托管 `main` 分支根目录

---

Merry Christmas 🎁