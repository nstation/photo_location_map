"""写真位置マップ デスクトップアプリ起動処理。"""

from __future__ import annotations

import base64
import os
import sys
from pathlib import Path

import webview


APP_NAME = "PhotoLocationMap"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".webp"}
# pywebviewのフィルター名は英数字・空白・文字のみ有効（「・」などの記号は不可）。
IMAGE_FILE_TYPES = ("JPEG WebP写真 (*.jpg;*.jpeg;*.webp)",)


def resource_path(filename: str) -> Path:
    """開発時とPyInstallerパッケージ内の両方で素材のパスを返す。"""
    base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base_dir / filename


def is_image(path: Path) -> bool:
    return path.suffix.lower() in IMAGE_SUFFIXES


class AppApi:
    """ネイティブUIとローカル写真読込をJavaScriptへ公開する。"""

    __slots__ = ("_window", "_selected_files")

    def __init__(self) -> None:
        # pywebviewはjs_apiの公開属性を再帰走査する。Windowを公開属性にすると
        # WebView2のCOMオブジェクトまで走査してUIスレッドを停止させるため、
        # JavaScriptへ公開しない内部状態は必ずアンダースコア付きで保持する。
        self._window: webview.Window | None = None
        # 直前にユーザーが選んだ写真の絶対パス。read_photoはこの一覧の
        # 番号だけを受け付け、任意のパスを読ませない。
        self._selected_files: tuple[Path, ...] = ()

    def _require_window(self) -> webview.Window:
        if self._window is None:
            raise RuntimeError("アプリケーションウィンドウが初期化されていません")
        return self._window

    def _store_selection(self, entries: list[tuple[str, Path]]) -> list[str]:
        """表示用パスで並べ替えて選択内容を保持し、表示用パスを返す。"""
        entries.sort(key=lambda entry: entry[0].casefold())
        self._selected_files = tuple(path for _, path in entries)
        return [display for display, _ in entries]

    def select_folder(self, include_subfolders: bool) -> dict[str, object] | None:
        """ネイティブダイアログを開き、選択フォルダ内の対象写真を返す。"""
        result = self._require_window().create_file_dialog(webview.FileDialog.FOLDER)
        if not result:
            return None

        folder = Path(result[0]).resolve()
        candidates = folder.rglob("*") if include_subfolders else folder.iterdir()
        entries: list[tuple[str, Path]] = []

        for path in candidates:
            if path.is_file() and is_image(path):
                try:
                    resolved = path.resolve()
                    relative = resolved.relative_to(folder)
                except (OSError, ValueError):
                    continue
                entries.append((relative.as_posix(), resolved))

        files = self._store_selection(entries)
        return {"folder_name": folder.name or str(folder), "files": files}

    def select_files(self) -> dict[str, object] | None:
        """ネイティブダイアログで写真を複数選択し、対象写真を返す。"""
        result = self._require_window().create_file_dialog(
            webview.FileDialog.OPEN,
            allow_multiple=True,
            file_types=IMAGE_FILE_TYPES,
        )
        if not result:
            return None

        paths: list[Path] = []
        seen: set[Path] = set()
        for item in result:
            try:
                path = Path(item).resolve()
            except OSError:
                continue
            if path in seen or not path.is_file() or not is_image(path):
                continue
            seen.add(path)
            paths.append(path)

        if not paths:
            self._selected_files = ()
            return {"folder_name": "", "files": []}

        # 別フォルダの写真が混在しても区別できるよう、共通の親フォルダからの
        # 相対パスを表示用パスにする（ドライブが異なる場合は絶対パス）。
        try:
            common = Path(os.path.commonpath([str(p.parent) for p in paths]))
        except ValueError:
            common = None

        entries: list[tuple[str, Path]] = []
        for path in paths:
            if common is not None:
                display = path.relative_to(common).as_posix()
            else:
                display = path.as_posix()
            entries.append((display, path))

        files = self._store_selection(entries)
        if len(paths) == 1:
            label = paths[0].name
        elif common is not None:
            label = f"{common.name or common}（{len(paths)} 件のファイル）"
        else:
            label = f"{len(paths)} 件のファイル"
        return {"folder_name": label, "files": files}

    def read_photo(self, index: int) -> dict[str, str]:
        """直前に選択した写真のうち、指定番号の写真をBase64で返す。"""
        if not self._selected_files:
            return {"error": "写真が選択されていません"}

        try:
            if not isinstance(index, int) or not 0 <= index < len(self._selected_files):
                raise ValueError("対象外のファイルです")
            path = self._selected_files[index]
            if not is_image(path) or not path.is_file():
                raise ValueError("対象外のファイルです")
            mime_type = "image/webp" if path.suffix.lower() == ".webp" else "image/jpeg"
            return {
                "data": base64.b64encode(path.read_bytes()).decode("ascii"),
                "mime_type": mime_type,
            }
        except (OSError, ValueError) as error:
            return {"error": str(error)}


def main() -> None:
    index_path = resource_path("index.html")
    if not index_path.is_file():
        raise FileNotFoundError(f"画面ファイルが見つかりません: {index_path}")

    webview.settings["OPEN_EXTERNAL_LINKS_IN_BROWSER"] = True
    api = AppApi()
    window = webview.create_window(
        APP_NAME,
        url=str(index_path),
        js_api=api,
        width=1024,
        height=600,
        min_size=(1024, 580),
        background_color="#f4f6f9",
    )
    api._window = window
    # ローカルHTTPサーバー経由でHTMLを表示する。
    # file://特有のブラウザ制限を避け、WindowsとmacOSで挙動を揃える。
    # このアプリはCookieやlocalStorageを使わない。Windows版WebView2で
    # 永続プロファイルを初めて作成するときの停止を避けるため、終了時に
    # ユーザーデータを破棄するプライベートモードで起動する。
    webview.start(http_server=True, private_mode=True)


if __name__ == "__main__":
    main()
