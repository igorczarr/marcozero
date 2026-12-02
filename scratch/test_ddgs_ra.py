from ddgs import DDGS
import time

def test_ra():
    try:
        ddgs = DDGS()
        results = list(ddgs.text('site:reclameaqui.com.br "agencia de marketing"', max_results=10))
        for r in results:
            print("Title:", r.get('title'))
            print("Href:", r.get('href'))
            print("Body:", r.get('body'))
            print('---')
    except Exception as e:
        print("DDGS Error:", e)

if __name__ == "__main__":
    test_ra()
