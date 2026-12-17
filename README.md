# 写真位置マップ

JPEG・WebP写真のEXIF GPS情報を読み取り、撮影場所をOpenStreetMapに表示する
Windows／macOS対応デスクトップアプリです。ユーザーインターフェースは
`index.html`で実装し、pywebviewのネイティブWebView内に表示します。
フォルダ／ファイル選択とローカル写真の読み込みはPython側のAPIを使用します。
ネイティブウィンドウのタイトルと配布ファイル名には`PhotoLocationMap`を使用し、
画面内には「写真位置マップ」と表示します。

## ダウンロード

Windows版（Python版）のリリースビルドはGitHub Releasesで配布しています。

- [最新リリースのページ](https://github.com/nstation/photo_location_map/releases/latest)
- [PhotoLocationMap.exe を直接ダウンロード](https://github.com/nstation/photo_location_map/releases/latest/download/PhotoLocationMap.exe)

## スクリーンショット

![サンプル写真の一覧と東京駅の撮影位置を表示した Python 版の画面](docs/screenshot.png)

Windows 版でサンプル画像を読み込んだ画面です。地図データ © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)

## 主な機能

- OSネイティブダイアログによる写真フォルダの選択
- OSネイティブダイアログによる写真ファイルの複数選択
- 写真一覧への複数ファイル／フォルダのドラッグ＆ドロップ
- サブフォルダを含む100件以上の写真読み込み
- 一覧へのサムネイル、撮影日時、GPS状態の表示
- 撮影位置への地図移動アニメーションの無効化
- 選択済み写真の再クリック、またはボタンによるEXIF情報表示
- OpenStreetMapでの撮影位置表示
- Googleマップの外部ブラウザ表示

## 対応環境

- Windows 10／11（64bit）
- macOS 12以降
- uv（ソース実行・ビルド時のみ。Python 3.10以降を自動管理）
- インターネット接続（OpenStreetMapの地図タイル表示に使用）

WindowsではMicrosoft Edge WebView2 Runtimeを使用します。Windows 10／11には通常
インストールされています。macOSでは標準のWebKitを使用します。

## 起動の安定性

Leafletとexifrは`vendor/`へ同梱しているため、起動時にCDNの応答を待ちません。
Google Fontsも使用せず、OS標準フォントで表示します。インターネット接続がない
場合も画面とEXIF解析機能は起動し、OpenStreetMapの地図タイルだけが未表示になります。

pywebviewへ公開するPython APIは`select_folder`、`select_files`、`read_photo`の3メソッドだけです。
`read_photo`は直前に選択した写真の番号だけを受け付け、任意のパスは読み込みません。
ネイティブウィンドウや選択フォルダなどの内部状態は非公開属性として保持し、
pywebviewがWebView／COMオブジェクトを公開APIとして再帰走査することによる起動時の
フリーズを防止します。この対策はWindowsとmacOSの共通コードに適用されます。

Windows版では、WebView2のCookieやローカルストレージを保持しないプライベート
モードを使用します。修正後のWindows配布版は実機で起動し、ウィンドウが応答状態に
なることを確認しています。Mac版は同じ共通対策を含みますが、macOS上でビルドして
初回起動を確認してください。ソースや同梱素材を変更した場合、既存の配布ファイル
には自動反映されないため、対象OS上で再ビルドが必要です。

## 開発環境の準備

ソース実行とビルドにはuvを使用します。プロジェクト内に`.venv`は作成しません。
uvが管理するPythonと一時隔離環境へ`requirements.txt`の依存関係をインストールします。

Windows：

```bat
winget install --id Astral-sh.uv
```

macOS：

```bash
brew install uv
```

## ソースから起動

### Windows

```powershell
cd photo_location_map
uv run --isolated --no-project --python ">=3.10" --with-requirements requirements.txt main.py
```

### macOS

```bash
cd photo_location_map
uv run --isolated --no-project --python ">=3.10" --with-requirements requirements.txt main.py
```

## アプリのビルド

PyInstallerはクロスコンパイルに対応していません。Windows版はWindows上で、
Mac版はMac上でそれぞれビルドしてください。

### Windows版

`build_windows.bat`をダブルクリックするか、コマンドプロンプトで実行します。

```bat
build_windows.bat
```

出力：

```text
PhotoLocationMap.exe
```

既存の`PhotoLocationMap.exe`がある場合は上書きします。実行中などの理由で
上書きできない場合は失敗終了し、調査用に作業フォルダを残します。

### Mac版

初回のみ実行権限を付け、その後スクリプトを実行します。

```bash
chmod +x build_mac.command
./build_mac.command
```

出力：

```text
PhotoLocationMap.app
```

ビルド時にローカル実行用のアドホック署名を付与します。日本語を含むバンドル名で
署名が失敗する環境があるため、実ファイル名は`PhotoLocationMap.app`です。
ネイティブウィンドウのタイトルは`PhotoLocationMap`です。
既存のアプリを安全に置き換えるため、一度`PhotoLocationMap.app.new`へコピーして
から`PhotoLocationMap.app`へ移動します。

別のMacへ配布する場合は、Apple Developer IDによる正式なコード署名と公証を
推奨します。アドホック署名のみのアプリは、Gatekeeperによって初回起動を
止められる場合があります。

Windows／macOSのビルドスクリプトは、ビルド成功後に`uv cache prune`を実行し、
不要なキャッシュと一時環境を整理します。再利用可能なパッケージキャッシュは
残る場合があります。すべて削除する場合は`uv cache clean`を実行してください。

PyInstallerは一時的に`build`、`build-spec`、`dist`を使用します。ビルドスクリプトは
完成した`PhotoLocationMap.exe`または`PhotoLocationMap.app`をプロジェクトルートへ
配置できたことを確認してから、これら3つの作業フォルダと`__pycache__`を削除します。
成果物と一時作業フォルダは`.gitignore`の対象です。

処理順序は「ビルド、成果物の確認、ルートへ配置、作業フォルダ削除、
`uv cache prune`」です。成果物の確認または配置に失敗した場合は、作業フォルダを
削除しません。

## フォルダ構成

```text
photo_location_map/
├── index.html           アプリ画面・写真処理
├── icon.png            画面とアプリのアイコン
├── main.py             デスクトップアプリ起動処理
├── vendor/             Leaflet・exifrとライセンス（アプリへ同梱）
├── build.py            OS判定とPyInstallerビルド
├── build_windows.bat   Windows用ビルドスクリプト
├── build_mac.command   macOS用ビルドスクリプト
├── requirements.txt    uvが読み込むPython依存パッケージ
├── 仕様.md             アプリ仕様
└── README.md           このファイル
```

## 使用方法

1. アプリを起動します。
2. 「フォルダを選択」または「ファイルを選択」を押すか、写真一覧へフォルダ／写真ファイルをD&Dします。
   「ファイルを選択」とD&Dでは、複数の写真を一度に読み込めます。
3. 一覧の未選択写真をクリックします。
4. GPS情報があれば撮影位置へ地図マーカーが移動します。
   「移動アニメーションを省略」をチェックすると、地図はアニメーションせず即座に移動します。
5. 選択中の同じ写真をもう一度クリックすると、マーカーを移動せずEXIF情報を表示します。
6. 「EXIF情報を表示」ボタンから開くこともできます。

## 制限事項

- 対応画像はJPEG（`.jpg`、`.jpeg`）とWebP（`.webp`）です。
- 画面とEXIF解析はオフラインでも起動します。地図タイルの表示にはインターネット接続が必要です。
- 写真は地図サービスへ送信しません。ブラウザ内でEXIFを解析します。
- Windows版とMac版の実行ファイルは、各OS上で個別に作成します。
- Mac版の最終動作確認は、ビルドしたmacOS実機上で行う必要があります。
- ビルドスクリプトの実行にはuvが必要です。配布アプリの利用者には不要です。
