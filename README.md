# BlenderMDX · Warcraft III → Blender 4.2+ → GLB

## Tiếng Việt

Nhập mô hình `.mdx`/`.mdl`, ảnh `.blp` và hoạt ảnh. Xem trước hiệu ứng hạt PRE2 và xuất một tệp `.glb` chuẩn glTF 2.0 kèm siêu dữ liệu `wc3_*`.

Python của Blender cần **Pillow** để giải mã ảnh `.blp`.

1. **Tải về:** Tải [io_scene_warcraft_3.zip](https://github.com/toolbyautoit-arch/Warcraft-3-Blender/releases/latest/download/io_scene_warcraft_3.zip), không dùng tệp **Source code (zip)** của GitHub.
2. **Cài đặt:** Trong Blender, mở **Edit → Preferences → Add-ons → Install from Disk**, chọn tệp ZIP vừa tải và bật tiện ích.
3. **Tài nguyên:** Tiện ích không kèm dữ liệu trò chơi. Nếu có `War3/Textures/Star8.blp`, đặt **Resource** trong tùy chọn tiện ích thành `War3`, không phải `Textures`.
4. **Sử dụng:** Chọn **File → Import → WarCraft 3**. Chọn bộ xương, nhấn `N` trong khung nhìn 3D và mở thẻ **WarCraft 3** để phát hoạt ảnh hoặc chọn **Export GLB for Game Engines**.

**Xem trước màu:** Trong tùy chọn tiện ích, **WC3 Standard Color Preview on Import** mặc định tắt. Nếu bật, tiện ích chuyển **View Transform** sang **Standard** cho toàn bộ cảnh sau khi nhập. Chọn **Restore Blender Colors** để khôi phục thiết lập màu trước đó.

**Đóng gói từ mã nguồn:** Từ thư mục gốc dự án, chạy `python tools/build_release.py` để tạo `dist/io_scene_warcraft_3.zip`.

**Giới hạn:** Hãy sao lưu `.blend` trước khi nhập hoặc xuất vì cảnh có thể thay đổi. Tiện ích chỉ hỗ trợ một phần Reforged HD. Màu sắc và chế độ hòa trộn cộng có thể khác trong trò chơi. GLB lưu thông số PRE2, không mô phỏng hạt.

## English

Import `.mdx`/`.mdl` models, `.blp` textures and animations. Preview PRE2 particles and export a single glTF 2.0 `.glb` with `wc3_*` metadata.

Blender’s Python environment needs **Pillow** to decode `.blp` textures.

1. **Download:** Get [io_scene_warcraft_3.zip](https://github.com/toolbyautoit-arch/Warcraft-3-Blender/releases/latest/download/io_scene_warcraft_3.zip), not GitHub’s **Source code (zip)** archive.
2. **Install:** In Blender, open **Edit → Preferences → Add-ons → Install from Disk**, select the downloaded ZIP and enable the add-on.
3. **Resources:** Game assets are not included. For `War3/Textures/Star8.blp`, set **Resource** in the add-on preferences to `War3`, not `Textures`.
4. **Use:** Choose **File → Import → WarCraft 3**. Select the armature, press `N` in the 3D Viewport and open **WarCraft 3** to play animations or choose **Export GLB for Game Engines**.

**Color preview:** In the add-on preferences, **WC3 Standard Color Preview on Import** is off by default. Enabling it sets **View Transform** to **Standard** for the entire scene after import. Choose **Restore Blender Colors** to restore the previous settings.

**Build from source:** Run `python tools/build_release.py` from the project root to create `dist/io_scene_warcraft_3.zip`.

**Limitations:** Back up your `.blend` before importing or exporting. Both can change the scene. Reforged HD support is partial. Colors and additive blending may differ from the game. GLB stores PRE2 parameters, not a particle simulation.

## Ghi công / Credits

Pavel_Blend, Torenjk, Nekuromu, nphucduc203.

[LICENSE](LICENSE): BSD-2-Clause · `blender_manifest.toml`: GPL-2.0-or-later.
