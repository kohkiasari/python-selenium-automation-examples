import sys # システム関連の標準ライブラリ

# 環境変数を読み込むためのライブラリ
from dotenv import load_dotenv
import os # 環境変数にアクセスするための標準ライブラリ

# selenium関連ライブラリ
from selenium import webdriver
from selenium.webdriver.common.by import By # 要素の検索方法指定
from selenium.webdriver.support.ui import Select # セレクトボックス操作用

from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.edge.options import Options as EdgeOptions

from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options as ChromeOptions

from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.firefox.options import Options as FirefoxOptions

import time # 処理待ち用

CONFIG_FILE_NAME = 'config.env'

# カレントディレクトリをスクリプトファイルのあるディレクトリに移動
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 環境変数存在チェック
if os.path.exists(CONFIG_FILE_NAME):
    load_dotenv(CONFIG_FILE_NAME) 
else:
    print(f"FATAL ERROR: 設定ファイル '{CONFIG_FILE_NAME}' がカレントディレクトリに存在しません。")
    print("WebDriverパスの取得に失敗します。処理を中断します。")
    sys.exit(1) # 実行をエラーコード1で中断

def createEdgeDriver(headLessMode=True):
    # WebDriverはブラウザ更新と共に確認が必要
    ## https://developer.microsoft.com/ja-jp/microsoft-edge/tools/webdriver/?ch=1&cs=3457492030&form=MA13LH
    print (os.getenv("EDGE_DRIVER_PATH"))
    service = EdgeService(os.getenv("EDGE_DRIVER_PATH"))

    # オプション設定
    options = EdgeOptions()
    if headLessMode:    
        options.add_argument("--headless=new") # ヘッドレスモード(画面非表示モード)

    # WebDriver初期化
    return webdriver.Edge(service=service, options=options)

def createChromeDriver(headLessMode=True):
    # WebDriverはブラウザ更新と共に確認が必要 chromedriverをダウンロード
    ## https://googlechromelabs.github.io/chrome-for-testing/
    service = ChromeService(os.getenv("CHROME_DRIVER_PATH"))

    # オプション設定
    options = ChromeOptions()
    if headLessMode:    
        options.add_argument("--headless=new") # ヘッドレスモード(画面非表示モード)

    # WebDriver初期化
    return webdriver.Chrome(service=service, options=options)

def createFirefoxDriver(headLessMode=True):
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

if __name__ == "__main__":
    driver = None
    try:
        driver = createEdgeDriver(False)
        # driver = createChromeDriver(False)
        # driver = createFirefoxDriver(False)
        
        # 指定URLへアクセス
        driver.get("https://blog-tips.sekenkodqx.jp/2019/09/20/uipath-test00001/")

        # 画面サイズ変更
        driver.set_window_size(1200,800) 

        # 値取得サンプル
        ## タイトル取得
        # print(driver.title)

        ## IDによる要素の取得例
        '''
        print( driver.find_element(By.ID, "search-3").text )
        print( driver.find_element(By.ID, "search-3").get_attribute("innerHTML") )
        '''
        ## クラス名による要素の取得例
        '''
        # elementsList = driver.find_elements(By.CLASS_NAME, "level-1") # 完全一致
        # elementsList = driver.find_elements(By.CSS_SELECTOR, r"[class^='level-']") # 前方一致
        # elementsList = driver.find_elements(By.CSS_SELECTOR, r"[class$='4']") # 後方一致
        # elementsList = driver.find_elements(By.CSS_SELECTOR, r"[class*='vel-']") # 部分一致
        for element in elementsList:
            print(element.get_attribute("class"))
            print(element.text)
        '''
        ## XPATHによる要素の取得例。XPATH調査はデベロッパーツールが楽
        '''
        element = driver.find_element(By.XPATH, r'//*[@id="wpcf7-f1678-p1679-o1"]/form/p[1]/label')
        print(element.get_attribute("class"))
        print(element.text)
        '''

        ## テキストボックスに値を入力する例。
        '''
        textBox1 = driver.find_element(By.XPATH, r'//*[@id="wpcf7-f1678-p1679-o1"]/form/p[1]/label/span/input')
        textBox1.clear() # 既存のテキストをクリア
        textBox1.send_keys("テスト太郎")

        textBox2 = driver.find_element(By.XPATH, r'//*[@id="wpcf7-f1678-p1679-o1"]/form/p[2]/label/span/textarea')
        textBox2.clear() # 既存のテキストをクリア
        textBox2.send_keys("こちらはテストです。\nよろしくお願いします。")
        '''
        ## ラジオボタンをチェックする例。
        '''
        radioButton = driver.find_element(By.XPATH, r'//*[@id="radio-251"]/span[2]/label/input')
        radioButton.click()
        '''

        ## セレクトボックスをチェックする例。
        '''
        selectElement = driver.find_element(By.XPATH, r'//*[@id="menu-388"]')
        selectObject = Select(selectElement) #  セレクトボックス操作用オブジェクトに変換
        selectObject.select_by_value("項目2") # value属性で選択
        '''
        ## ボタンをクリックする例。
        '''
        driver.find_element(By.XPATH, r'//*[@id="wpcf7-f1678-p1679-o1"]/form/p[5]/input').click()

        # 明示的な待機（新しい要素が出現するまで待つ） コード例だけ。動作はしない
        WebDriverWait(driver, TIMEOUT_SECONDS).until(
            # 成功メッセージ要素がDOMに存在し、表示されるまで待つ
            EC.presence_of_element_located((By.ID, SUCCESS_ELEMENT_ID))
        )
        '''

        # サーバーアクセスの負荷軽減
        #time.sleep(5) # 5秒待機
        print("確認後、コンソールでEnterキーを押してブラウザを閉じます。")
        input()
    except Exception as e:
        print(f"エラー: {e}")
    finally: 
        if driver:
            driver.quit() # ブラウザ終了
        print('Exit')