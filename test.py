import streamlit as st
import pandas as pd
import random
import requests
import json
import os

st.title('カスタム1日1行日記')
st.write('毎日の出来事や予定を1行で記録しよう')

if not os.path.exists('test_diary.csv'):
    empty_df = pd.DataFrame(columns=['日付', '気分', '日記', '晩御飯', '明日のやること', '使った金額', '推し活メモ', '勉強時間', 'AIコメント'])
    empty_df.to_csv('test_diary.csv', index=False)

if not os.path.exists('oshi_events.csv'):
    empty_oshi = pd.DataFrame(columns=['推しの名前', 'イベント名', 'あと何日'])
    empty_oshi.to_csv('oshi_events.csv', index=False)

df = pd.read_csv('test_diary.csv')
oshi_df = pd.read_csv('oshi_events.csv')

st.sidebar.title('機能のON / OFF設定')
use_dinner = st.sidebar.selectbox('今日の晩御飯メモ', ['ON', 'OFF'])
use_kakeibo = st.sidebar.selectbox('家計簿モード', ['OFF', 'ON'])
use_oshi = st.sidebar.selectbox('推し活・複数イベントモード', ['OFF', 'ON'])
use_study = st.sidebar.selectbox('勉強時間トラッカーモード', ['OFF', 'ON'])
use_fortune = st.sidebar.selectbox('今日のラッキーカラー占い', ['OFF', 'ON'])

st.sidebar.write('---')
st.sidebar.title('AIコメント設定')
use_ai = st.sidebar.selectbox('コメントをもらう', ['ON', 'OFF'])
api_key = 'AQ.Ab8RN6JXRRH6Q6JoOg8Szsofa2dG9ESyi_mfg4oMOOABuiPd8w'
if use_ai == 'ON':
    api_key = st.sidebar.text_input('Gemini APIキー', api_key, type='password')

if use_oshi == 'ON':
    st.sidebar.write('---')
    st.sidebar.write('推し活イベントを追加')
    oshi_name = st.sidebar.text_input('推しの名前', '推し')
    event_name = st.sidebar.text_input('イベント名', 'ライブ')
    days_left = st.sidebar.slider('イベントまであと何日？', 0, 100, 14)
    
    if st.sidebar.button('イベントを追加する'):
        new_event = pd.DataFrame([{'推しの名前': oshi_name, 'イベント名': event_name, 'あと何日': days_left}])
        oshi_df = pd.concat([oshi_df, new_event], ignore_index=True)
        oshi_df.to_csv('oshi_events.csv', index=False)
        st.sidebar.write('追加しました！')
        
    if st.sidebar.button('イベントをリセット'):
        oshi_df = pd.DataFrame(columns=['推しの名前', 'イベント名', 'あと何日'])
        oshi_df.to_csv('oshi_events.csv', index=False)
        st.sidebar.write('リセットしました！')

if use_oshi == 'ON':
    st.write('推し活イベント一覧')
    if len(oshi_df) > 0:
        st.table(oshi_df)
    else:
        st.write('左のサイドバーから推しイベントを追加してください。')

if use_fortune == 'ON':
    colors = [
        'レッド（やる気が湧いてくる日）',
        'ブルー（落ち着いて集中できる日）',
        'イエロー（楽しいことが舞い込む日）',
        'グリーン（リラックスして過ごせる日）',
        'パープル（直感が冴える日）',
        'オレンジ（元気いっぱいに動ける日）',
        'ピンク（優しい気持ちになれる日）',
        'ホワイト（新しいスタートにぴったりの日）',
        'ブラック（自分のペースを守れる日）',
        'ゴールド（特別なラッキーがあるかも？）',
        'シルバー（クールに物事をこなせる日）',
        'ライトブルー（気分がスッキリ晴れる日）'
    ]
    color_codes = [
        '#FF4B4B',
        '#1E90FF',
        '#FFD700',
        '#32CD32',
        '#9370DB',
        '#FF8C00',
        '#FF69B4',
        '#FFFFFF',
        '#222222',
        '#DAA520',
        '#C0C0C0',
        '#87CEFA'
    ]
    num = random.randint(0, len(colors) - 1)
    
    st.write('今日のラッキーカラー占い')
    st.write('今日のラッキーカラー： ' + colors[num])
    st.color_picker(color_codes[num])

st.write('前回決めた「今日やること」')
if len(df) > 0:
    last_todo = str(df.loc[len(df) - 1, '明日のやること'])
    if last_todo != 'nan' and last_todo != '':
        todo_list = last_todo.split('|')
        for item in todo_list:
            if item != '':
                st.write('・ ' + item)
    else:
        st.write('前回のタスクはありません。')
else:
    st.write('まだ記録がありません。')

st.write('---')

st.write('### 今日の記録')
date = st.text_input('日付（例: 2026/12/3）')
mood = st.selectbox('今日の気分', ['最高', 'まあまあ', '疲れた', 'モヤモヤ'])
text = st.text_input('今日の1行日記（60文字まで）')

dinner = ''
if use_dinner == 'ON':
    dinner = st.text_input('今日の晩御飯')

next_todo_raw = st.text_area('明日のやらないといけない事（改行して複数書けます）')

money = 0
if use_kakeibo == 'ON':
    money = st.slider('今日使ったお金（円）', 0, 10000, 1000)

oshi_memo = ''
if use_oshi == 'ON':
    oshi_memo = st.text_input('今日の推し活メモ')

study_min = 0
if use_study == 'ON':
    study_min = st.slider('今日の勉強時間（分）', 0, 300, 30)

if st.button('日記を記録する'):
    if text == '':
        st.write('1行日記を入力してください。')
    else:
        if use_ai == 'ON' and api_key != '':
            url = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=' + api_key
            prompt = '日記「' + text + '」（気分：' + mood + '）に、50文字以内で温かい1行コメントを絵文字なしで返してください。'
            data = {'contents': [{'parts': [{'text': prompt}]}]}
            headers = {'Content-Type': 'application/json; charset=UTF-8'}
            response = requests.post(url, headers=headers, data=json.dumps(data))
            result = response.json()
            if 'candidates' in result:
                reply = result['candidates'][0]['content']['parts'][0]['text']
            else:
                reply = 'AIとの通信でエラーが出ました。APIキーの種類を確認してください。'
        else:
            replies = [
                '今日も記録できて素晴らしいです！',
                'お疲れ様でした！ゆっくり休んでください。',
                '良い1日でしたね！明日も応援しています。'
            ]
            reply = random.choice(replies)
            
        next_todo_saved = next_todo_raw.replace('\n', '|')
        
        new_data = pd.DataFrame([{
            '日付': date,
            '気分': mood,
            '日記': text,
            '晩御飯': dinner,
            '明日のやること': next_todo_saved,
            '使った金額': money,
            '推し活メモ': oshi_memo,
            '勉強時間': study_min,
            'AIコメント': reply
        }])
        df = pd.concat([df, new_data], ignore_index=True)
        df.to_csv('test_diary.csv', index=False)
        
        st.write('メッセージ')
        st.write(reply)