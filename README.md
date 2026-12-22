# Language menu lab

切换语言时，对应国家的景色会从菜单里升起来。本地体验页，用来试动画和新增国家。

![韩国](docs/ko-menu.png)

## 启动

```bash
npm install
npm run dev
```

打开 http://localhost:3010 。

## 目录

- `countries/`：菜单组件。`words.ts` 是语言和翻译，`lands.ts` 是每个国家有哪些图层、怎么出场，`land.tsx` 负责画动画
- `public/media/countries/<语言>/`：各国图层，透明 WebP
- `blender/`：韩国的建模脚本 `ko.py`、远程渲染 `render.sh`、转 WebP 的 `pack.py`

## 加一个国家

1. 复制 `blender/ko.py`，换掉地标和小物件，并更新 `LAYERS`。灯光、机位、树、灯笼可以直接用。
2. 渲染并转成 WebP（需要 Blender 5.2 以上；`pack.py` 要 Pillow，里面的 `SRC`、`DST` 和合成顺序要改成新国家）：

   ```bash
   BLENDER_HOST=<ssh 别名> bash blender/render.sh ko
   cd blender && python3 pack.py
   ```

3. 在 `words.ts` 加语言代码、名称和 7 个词，在 `lands.ts` 加图层。漏了哪一处，`npm run typecheck` 会报错。

图片约定：画布 1624 × 868（菜单里是 232 × 124），每层画在最终位置上；主体放右侧，左边留给菜单文字；底边贴着分隔线。

## 来源

组件源码和原有十个国家的图片来自 [UI Library Lab 的 Language menu](https://uilibrary.dev/lab/countries)，版权归原作者。它的许可页没有单独说明 Lab，所以**本仓库保持私有，不要公开**。

韩国的图层、翻译和 `blender/` 是后加的。韩文翻译还没有经懂韩语的人确认；飘落的花瓣借用日本的樱花瓣。
