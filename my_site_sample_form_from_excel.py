"""
Excelデータ統合とWebフォーム自動送信スクリプト。

このスクリプトは以下の2つの主要な処理を実行します:

1. Excelデータ統合:
   単一のExcelファイル内の各シートに存在する縦型（フォーム形式）のデータを読み込み、
   すべてのシートを横型（項目が列、値が行）の単一データフレームに統合します。
   （os.chdirによるパス安定化、pd.ExcelFileによるメモリ効率化）

2. Webフォーム自動送信:
   統合されたデータフレームの各行（1レコード＝1ユーザー）を使用し、
   Webブラウザ（Firefox）を自動操作（Selenium）して、指定されたWebフォームに
   データを入力し、送信処理を繰り返します。

主な機能:
- Excelファイルの存在確認とパスの安定化
- 全シートの読み込みと自動的な転置（縦型→横型）
- データフレームの行ごとのWebフォームへの自動入力・送信
- 処理後のデータフレームの統合とエラーハンドリング

使用ライブラリ:
- pandas, openpyxl (データ処理)
- selenium (ブラウザ自動操作)
- dotenv (環境変数ファイルからの設定読み込み)

実行要件:
- pip install pandas openpyxl selenium python-dotenv
- 環境変数ファイル (config.env) に GeckoDriver および Firefox のパス設定が必要。
"""
import pandas as pd
import os
import sys
from dotenv import load_dotenv

# selenium関連ライブラリ
from selenium import webdriver
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.common.by import By # 要素の検索方法指定
from selenium.webdriver.support.ui import Select # セレクトボックス操作用
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

import time # 処理待ち用

# 環境変数ファイル名
CONFIG_FILE_NAME = 'config.env'

# 入力元Excelファイルパス
EXCEL_FILE_PATH = './Input/my_site_sample_form_from_excel.xlsx'

# 日本語列名とPythonでアクセス可能な英語列名の対応を定義
COLUMN_MAPPING = {
    'お名前': 'Name',
    '都道府県': 'Prefecture',
    '性別': 'Gender',
    'メールマガジン': 'Newsletter_Opt_in'
}

def createFirefoxDriver(headLessMode=True):
    """
    Firefox用WebDriverを作成して返す。 
    事前に環境変数ファイル(config.env)で以下を設定しておく必要がある:
    - GECKO_DRIVER_PATH: geckodriverのパス
    - FIREFOX_BINARY_PATH: Firefoxブラウザの実行ファイルパス          
    """
    # WebDriverはブラウザ更新と共に確認が必要 
    ## https://github.com/mozilla/geckodriver/releases
    service = FirefoxService(os.getenv("GECKO_DRIVER_PATH"))
    # オプション設定
    options = FirefoxOptions()
    if headLessMode:    
        options.add_argument("--headless") # ヘッドレスモード(画面非表示モード)
    options.binary_location = os.getenv("FIREFOX_BINARY_PATH")

    # WebDriver初期化
    return webdriver.Firefox(service=service, options=options)

def transform_vertical_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    縦型（項目が行、値が隣の列）のデータフレームを、横型（項目が列、値が行）に転置する。
    """
    # 1. 0列目（項目名）をインデックスとして設定
    # 2. 転置 (.T) を実行
    # 3. 列名として残ったインデックスを削除 (.rename_axis)
    # 4. 行インデックスをリセットし、ヘッダーを確定 (.reset_index)
    df_transposed = df.set_index(df.columns[0]).T
    df_transposed = df_transposed.rename_axis(None, axis=1).reset_index(drop=True)
    
    return df_transposed

if __name__ == "__main__":
    exit_code = 0
    driver = None
    try:
        # カレントディレクトリをスクリプトファイルのあるディレクトリに移動
        os.chdir(os.path.dirname(os.path.abspath(__file__)))

        # 環境変数存在チェック
        if os.path.exists(CONFIG_FILE_NAME):
            load_dotenv(CONFIG_FILE_NAME) 
        else:
            print(f"設定ファイル '{CONFIG_FILE_NAME}' がカレントディレクトリに存在しません。")
            print("WebDriverパスの取得に失敗します。処理を中断します。")
            sys.exit(1) # 実行をエラーコード1で中断

        if not os.path.exists(EXCEL_FILE_PATH):
             print(f"エラー: ファイルが存在しません。先にExcelファイルを作成してください: {EXCEL_FILE_PATH}")
             sys.exit(1)

        all_sheets_data = [] # 全シートのデータを格納するリスト

        # ExcelFileオブジェクトの利用 (複数シート処理のベストプラクティス)
        with pd.ExcelFile(EXCEL_FILE_PATH, engine='openpyxl') as xls:
            
            # 全シート名を取得し、処理対象を決定
            sheet_names = xls.sheet_names
            #print(f"ファイル内の全シート名: {sheet_names}")

            # 各シートを読み込み、転置関数を適用し、リストに追加
            for sheet_name in sheet_names:
                # header=Noneで読み込むと、すべてのデータをデータとして取得
                df_raw = pd.read_excel(xls, sheet_name=sheet_name, header=None)

                # 転置とクリーンアップを実行
                df_transformed = transform_vertical_data(df_raw)
                #print(df_transformed)

                # どのシートからのデータかを示す識別子を追加
                df_transformed['Source_Sheet'] = sheet_name
                #print(df_transformed)

                #print("-----")

                # リストに追加
                all_sheets_data.append(df_transformed)

        #print ( all_sheets_data )
        # 最終的なデータフレームとして結合
        # ignore_index=Trueで、元のシートごとのインデックスを破棄し、連続した新しいインデックスを振る
        # より明確な中間変数名を使ってから、後続コード互換のため final_df に代入
        consolidated_df = pd.concat(all_sheets_data, ignore_index=True)
        #print(consolidated_df)

        # 列名を日本語から英語に変換
        final_df = consolidated_df.rename(columns=COLUMN_MAPPING)

        # WebDriver作成
        driver = createFirefoxDriver(False)
        # 画面サイズ変更
        driver.set_window_size(1200,800) 
        for row in final_df.itertuples():
            driver.get("https://blog-tips.sekenkodqx.jp/2019/09/25/uipath-test00004/")


            # お名前
            text_box_Name = driver.find_element(By.XPATH, r'//*[@id="name"]')
            text_box_Name.clear() 
            text_box_Name.send_keys(row.Name)

            # 都道府県 セレクトボックス選択
            select_prefecture_element = driver.find_element(By.XPATH, r'//*[@id="city"]')
            select_prefecture_object = Select(select_prefecture_element) #  セレクトボックス操作用オブジェクトに変換
            select_prefecture_object.select_by_value(row.Prefecture) # value属性で選択

            # 性別 ラジオボタン選択
            if row.Gender == '女性':
                radio_button_gender = driver.find_element(By.XPATH, r'//*[@id="gender"]/span[1]/label/input')
            elif row.Gender == '男性':
                radio_button_gender = driver.find_element(By.XPATH, r'//*[@id="gender"]/span[2]/label/input')
            else:
                radio_button_gender = driver.find_element(By.XPATH, r'//*[@id="gender"]/span[3]/label/input')
            radio_button_gender.click()
            
            # メールマガジン チェックボックス選択
            if row.Newsletter_Opt_in == '希望する':
                checkbox_newsletter = driver.find_element(By.XPATH, r'//*[@id="mail"]/span/input')
                # チェックが入っていない場合のみクリックしてチェックを入れる
                if not checkbox_newsletter.is_selected():
                    checkbox_newsletter.click()

            # 送信ボタンをクリック
            driver.find_element(By.XPATH, r'//*[@id="submit"]').click()
           
            # 送信の完了確認 10秒待機
            WebDriverWait(driver, 10).until(
                # 成功メッセージ要素がDOMに存在し、表示されるまで待つ
                EC.presence_of_element_located((By.XPATH, r'//*[@id="wpcf7-f10191-p10192-o1"]/form/div'))
            )

            # サーバーアクセスの負荷軽減
            time.sleep(5) # 5秒待機
        
        exit_code = 0
    except TimeoutException:
        print("エラー: 要素の待機中にタイムアウトが発生しました。")
        exit_code = 1
    except ImportError:
        print("エラー: openpyxlが不足しています。`pip install openpyxl`を実行してください。")
        exit_code = 1
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        exit_code = 1
    finally: 
        if driver:
            driver.quit() # ブラウザ終了
        print('Exit')
        sys.exit(exit_code)