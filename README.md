# Language menu lab

切换语言时，对应国家的景色会从菜单里升起来。本地体验页，用来试动画和新增国家。

![韩国](docs/ko-menu.png)

![意大利](docs/it-menu.png)

![泰国](docs/th-menu.png)

![俄罗斯](docs/ru-menu.png)

## 启动

```bash
npm install
npm run dev
```

打开 http://localhost:3010 。

## 目录

- `countries/`：菜单组件。`words.ts` 是语言和翻译，`lands.ts` 是每个国家有哪些图层、怎么出场，`land.tsx` 负责画动画
- `public/media/countries/<语言>/`：各国图层，透明 WebP
- `blender/`：`kit.py` 是公用的材质、形体、树、山、灯光和机位；`ko.py`（韩国）、`it.py`（意大利）、`th.py`（泰国）、`ru.py`（俄罗斯）只写各自的东西；`snow.py` 画俄罗斯的雪花；`render.sh` 远程渲染，`pack.py` 转 WebP

## 加一个国家

1. 参照 `blender/it.py` 新建一个脚本，`from kit import *`，建好各图层后交给 `render()`。再在 `pack.py` 的 `COUNTRIES` 里写上图层顺序和远山淡出的位置。
2. 渲染并转成 WebP（需要 Blender 5.2 以上；`pack.py` 要 Pillow）：

   ```bash
   BLENDER_HOST=<ssh 别名> bash blender/render.sh it
   python3 blender/pack.py it
   ```

3. 在 `words.ts` 加语言代码、名称和 7 个词，在 `lands.ts` 加图层。漏了哪一处，`npm run typecheck` 会报错。有上下叠加符号的文字（如泰文、印地文）还要看 `words.ts` 的 `lettersOf`，符号要跟着字母一起动。

图片约定：画布 1624 × 868（菜单里是 232 × 124），每层画在最终位置上；主体放右侧，左边留给菜单文字（第三行文字大约到 x=127，白色物体别压在它上面，深色主题下会看不清）；底边贴着分隔线。

## 来源

组件源码和原有十个国家的图片来自 [UI Library Lab 的 Language menu](https://uilibrary.dev/lab/countries)，版权归原作者。它的许可页没有单独说明 Lab，所以**本仓库保持私有，不要公开**。

韩国、意大利、泰国、俄罗斯的图层、翻译和 `blender/` 是后加的，这四种翻译还没有经母语者确认。借用的图：韩国的花瓣用日本的樱花瓣，意大利的鸽子用英语的，泰国的河水用土耳其的海。
