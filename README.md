# Python Selenium Web Automation Examples (Python)

## ℹ️ 概要

本リポジトリは、PythonとSelenium (WebDriver) を使用したWebブラウザの自動操作、要素の取得、フォーム入力、および環境設定の**コードサンプル集**です。

* **目的:** Seleniumの学習、プロトタイプ開発、およびロバストなコード構造の参考を目的としています。
* **非実運用:** 永続的なデータ収集や商用利用を目的としたものではありません。

---

## ⚙️ 環境構築手順

このプロジェクトを実行するには、Python 3.6以上と、使用するブラウザに対応したWebDriverが必要です。

#### 1. リポジトリのクローン
```bash
git clone [リポジトリのURL]
cd python-selenium-automation-examples
````

#### 2\. 仮想環境の作成と起動

仮想環境を `./.python-selenium-automation-examples` という名前で作成し、アクティベートします。

```bash
# 仮想環境の作成
python -m venv .python-selenium-automation-examples

# 仮想環境のアクティベート (Windows: cmd.exe)
.\.python-selenium-automation-examples\Scripts\activate.bat
```

#### 3\. 依存ライブラリのインストール

`requirements.txt`に記載された依存関係をインストールします。

```bash
pip install -r requirements.txt
```

-----

## ⚠️ 実行に必要な設定

プロジェクトを実行する前に、**WebDriverとブラウザのパス**を外部設定ファイルに記述する必要があります。

#### 1\. WebDriverのダウンロード

以下のリンクから、ご自身のブラウザバージョンに合ったWebDriverをダウンロードし、任意のフォルダに配置してください。

  * **Chrome:** [Chrome for Testing WebDriver Downloads](https://googlechromelabs.github.io/chrome-for-testing/)
  * **Edge:** [Microsoft Edge WebDriver](https://developer.microsoft.com/microsoft-edge/tools/webdriver/)
  * **Firefox:** [GeckoDriver Releases](https://github.com/mozilla/geckodriver/releases)

#### 2\. `config.env` ファイルの作成

プロジェクトのルートディレクトリに **`config.env`** ファイルを新規作成し、ダウンロードしたWebDriverおよびFirefoxブラウザ本体の**絶対パス**を記述してください。

```env
# config.env の例 (パスはご自身の環境に合わせて修正してください)
EDGE_DRIVER_PATH="C:/webdriver/msedgedriver.exe"
CHROME_DRIVER_PATH="C:/webdriver/chromedriver.exe"
GECKO_DRIVER_PATH="C:/webdriver/geckodriver.exe"

# Firefoxを使用する場合のみ必須: Firefoxブラウザ本体の実行ファイルパス
FIREFOX_BINARY_PATH="C:/Program Files/Mozilla Firefox/firefox.exe"
```

-----

## 🚀 実行方法

メインスクリプトは `web_automation.py` です。このファイル内の `if __name__ == "__main__":` ブロックを修正して、使用するブラウザを選択してください。

#### 1\. ブラウザの選択

`web_automation.py` を開き、`try`ブロック内で実行したいブラウザの関数をコメントアウトを解除して有効にします。

```python
if __name__ == "__main__":
    # ...
    try:
        # Chrome を使用する場合:
        # driver = createChromeDriver(False) 
        
        # Edge を使用する場合:
        # driver = createEdgeDriver(False)
        
        # Firefox を使用する場合:
        driver = createFirefoxDriver(False) # ← これが有効化されている
        
        # ... 後続の操作 ...
```

#### 2\. スクリプトの実行

仮想環境がアクティベートされた状態で、以下のコマンドを実行します。

```bash
python web_automation.py
```

実行後、ブラウザが起動し、コンソールで `Enter` キーが押されるまで停止します。

```
```