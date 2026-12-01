#!/usr/bin/env python3
"""Build additive worker-taskbook training releases from the official sample analysis.

These are teaching walkthroughs using synthetic data, not the unpublished task*.tar packages
or scored exam copies. Existing releases and student folders are never overwritten.
"""
from __future__ import annotations
import hashlib, json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'shared'))
from course_manifest import tree_checksum
MANIFEST = ROOT / 'curriculum/manifest.json'
RELEASES = ROOT / 'curriculum/releases'

def md(text): return {'cell_type':'markdown','metadata':{},'source':text.splitlines(keepends=True)}
def code(text): return {'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':text.splitlines(keepends=True)}
def notebook(cells):
    for index, cell in enumerate(cells):
        cell['id'] = hashlib.sha1(f"{index}:{''.join(cell['source'])}".encode()).hexdigest()[:8]
    return {'cells':cells,'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.11.0'}},'nbformat':4,'nbformat_minor':5}
def save_nb(path,cells):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(notebook(cells),ensure_ascii=False,indent=1)+'\n',encoding='utf-8')

def add_doc_release(rid,module,day,title,destination,filename,cells,points):
    target=RELEASES/rid
    target.mkdir(parents=True,exist_ok=True)
    save_nb(target/filename,cells)
    return {'release_id':rid,'module':module,'day':day,'title':title,
      'description':'职工组官方样题考点训练路线；使用合成教学数据，不含官方 task*.tar 或成绩判定。',
      'version':'1','destination':destination,'groups':['worker'],'knowledge_points':points,
      'prerequisites':[],'notebooks':[filename],'estimated_minutes':180,'difficulty':'进阶',
      'quality_gates':[{'result':'UNVERIFIED','reason':'新增职工组课程；需教师审核、教师参考解与评分验收，不宣称官方完整验收。'}],
      'published':False,'approval_note':'开发候选，未授权生产发布；职工组账号/下发过滤需随Portal+Hub代码一起部署。'}

def build():
    data=json.loads(MANIFEST.read_text(encoding='utf-8'))
    entries=data['releases']; existing={e['release_id'] for e in entries}
    created=[]
    m1='worker-module1-text-preprocess-v1'
    if m1 not in existing:
      cells=[md('''# 职工组模块一：通信文本预处理\n\n**训练依据**：职工组任务书模块一，步骤1–7（35处填空）。这是按公开PDF要求编写的教学路线，不是官方 task1.tar。数据为合成英文通信文本。\n\n## 考点路线\n1. 数据集构造：warnings、NLTK路径、随机种子、列表合并、DataFrame、`to_string(index=False)`。\n2. 清理：词数、文本去重、缺失值统计与填充、小写化。\n3. 分词：`word_tokenize` 与 `sent_tokenize`。\n4. 停用词：默认集合、保留词集合差、自定义词合并。任务书未规定自定义词，需标注为练习选择。\n5. 词干提取与词形还原：PorterStemmer、WordNetLemmatizer、独立复制列。\n6. N-gram：偏移切片、`zip`、`extend`。\n7. 图表和保存：2×2子图、类别频数、饼图、`tight_layout`、UTF-8 CSV、`head()`。\n\n> 官方PDF未给 task1.tar、指定数据和自定义停用词；本课不能替代缺失的官方资源，也不把自选内容说成官方参数。'''),
       md('## 1. 构造可复现的教学数据'),
       code('''import random, warnings\nimport numpy as np\nimport pandas as pd\n\nwarnings.filterwarnings('ignore')\nrandom.seed(42); np.random.seed(42)\ncustomer_service = [{'id':1,'category':'customer_service','text':'Please check my mobile signal'}]\ntech_reports = [{'id':2,'category':'technical_report','text':'Network latency improved today'}]\nsocial_media = [{'id':3,'category':'social_media','text':'I cannot send a message'}]\ndf = pd.DataFrame(customer_service + tech_reports + social_media)\nprint(df[['id','category','text']].head(10).to_string(index=False))'''),
       md('## 2. 清理与NLTK处理'),
       code('''df['word_count'] = df['text'].apply(lambda x: len(x.split()))\ndf = df.drop_duplicates(subset='text', keep='first')\nmissing = df.isnull().sum()\ndf['text'] = df['text'].fillna('').str.lower()\nprint(missing.to_dict(), df['word_count'].tolist())'''),
       code('''import nltk\nfrom nltk.tokenize import word_tokenize, sent_tokenize\nfrom nltk.corpus import stopwords\nfrom nltk.stem import PorterStemmer, WordNetLemmatizer\n\n# 使用镜像已安装的NLTK资源；如本机资源路径不同，先检查 nltk.data.path。\nprint(word_tokenize('The network is working.'))\nprint(sent_tokenize('First sentence. Second sentence.'))\nstop_words = set(stopwords.words('english'))\nkeep_words = {'not','no','nor'}  # 练习选择；PDF没有给定具体词表\ncustom_stop = stop_words - keep_words\nextra_words = {'please','thanks'}  # 练习选择，不是官方固定答案\nall_stop = custom_stop | extra_words\nstemmer = PorterStemmer(); lemmatizer = WordNetLemmatizer()\ntokens = word_tokenize(df.loc[0,'text'])\ndf['tokens_stemmed'] = df['text'].apply(lambda text: [stemmer.stem(w) for w in word_tokenize(text) if w.isalpha()])\ndf['tokens_lemmatized'] = df['text'].apply(lambda text: [lemmatizer.lemmatize(w) for w in word_tokenize(text) if w.isalpha()])\ndf['tokens_stemmed_copy'] = df['tokens_stemmed'].copy()\nprint(stemmer.stem('connected'), lemmatizer.lemmatize('messages'), df['tokens_stemmed_copy'].iloc[0])'''),
       md('## 3. N-gram与可视化/导出'),
       code('''tokens = ['network','service','quality','improved']\nn = 2\nngrams = list(zip(*[tokens[i:] for i in range(n)]))\nall_ngrams = []; all_ngrams.extend(ngrams)\nprint(all_ngrams)'''),
       code('''import matplotlib.pyplot as plt\nfig, axes = plt.subplots(2, 2, figsize=(14, 10))\ncounts = df['category'].value_counts()\naxes[0,0].pie(counts, labels=counts.index, autopct='%1.1f%%')\naxes[0,0].set_title('Category share (synthetic)')\naxes[0,1].bar(counts.index, counts.values)\nplt.tight_layout()\nfrom pathlib import Path\nout = Path('telecom_preprocessed_data.csv')\nif not out.exists():\n    df.to_csv(out, index=False, encoding='utf-8')\nelse:\n    print('输出文件已存在，为保护个人文件，本课不覆盖：', out)\ndisplay(df.head())'''),
       md('## 4. 自查清单\n- 区分词干提取和词形还原；分别检查输入、输出。\n- `fit_transform`只用于训练语料；本模块为预处理练习，不要把N-gram顺序打乱。\n- 保存文件前检查路径；不要覆盖已有个人数据。\n- 完成后对照职工组PDF模块一步骤1–7逐项自查；本Notebook没有自动评分。')]
      created.append(add_doc_release(m1,'module1',1,'职工组模块一：通信文本预处理','职工组训练/模块一_文本预处理','01_职工组模块一训练.ipynb',cells,['NLTK','文本清理','词干与词形还原','N-gram','Matplotlib']))
    m2='worker-module2-sms-classification-v1'
    if m2 not in existing:
      cells=[md('''# 职工组模块二：垃圾短信分类\n\n**训练依据**：职工组任务书模块二步骤2–7（19处填空）。这是基于公开PDF制作的练习课，不是官方 task2.tar。数据为本课合成短信，仅用于演示；模型指标不代表真实短信效果。\n\n## 对照考点\nTSV读取与空格清理 → 英文停用词 → 训练集拟合TF-IDF、测试集只transform → Dataset/DataLoader → 输入维度与1024隐藏层 → StepLR(step_size=10, gamma=0.7) → train/eval → confusion matrix、ROC-AUC → 单条文本预测。\n\nPDF未给出数据文件、编码、max_features、划分比例和模型其余细节。此课标注练习选择，非官方固定参数。'''),
       md('## 1. 仅用合成数据理解TSV和特征拟合'),
       code('''import pandas as pd\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.metrics import confusion_matrix, roc_auc_score\n\nrows = [\n (0,'meeting moved to monday'),(0,'please call me after work'),(0,'your report is ready'),(0,'can we talk tomorrow'),\n (0,'thanks for your help'),(0,'the package arrived today'),(0,'see you at the office'),(0,'the network is stable'),\n (0,'I will send the file'),(0,'lunch starts at noon'),(0,'your appointment is confirmed'),(0,'the class begins soon'),\n (1,'claim your free prize now'),(1,'winner click this link'),(1,'urgent claim cash reward'),(1,'free offer reply now'),\n (1,'win a gift click here'),(1,'limited prize claim today'),(1,'congratulations get free cash'),(1,'urgent offer call now'),\n (1,'claim reward before midnight'),(1,'free bonus click now'),(1,'winner get your prize'),(1,'cash reward reply today')]\nfrom pathlib import Path\nsource = Path('synthetic_sms_training.tsv')\nif not source.exists():\n    source.write_text(''.join(f'{label}\\t{text}\\n' for label,text in rows), encoding='utf-8')\nraw = pd.read_csv(source, sep='\\t', header=None, encoding='utf-8')\nraw.columns = ['label','text']\ndf = raw.copy()\nfrom nltk.corpus import stopwords\nstop_words = set(stopwords.words('english'))\ndf['text'] = df['text'].fillna('').apply(lambda text: ' '.join(w for w in text.split() if w.lower() not in stop_words))\nX_train, X_test, y_train, y_test = train_test_split(df.text, df.label, test_size=.25, random_state=42, stratify=df.label)\nmax_features = 1000  # 练习设定；PDF未规定这个值\nvectorizer = TfidfVectorizer(max_features=max_features, stop_words='english')\nX_train_vec = vectorizer.fit_transform(X_train).toarray()\nX_test_vec = vectorizer.transform(X_test).toarray()\nprint(X_train_vec.shape, X_test_vec.shape)\nassert X_train_vec.shape[1] == X_test_vec.shape[1]'''),
       md('## 2. Dataset、DataLoader与MLP'),
       code('''import torch\nfrom torch import nn\nfrom torch.utils.data import Dataset, DataLoader\n\nclass SpamDataset(Dataset):\n    def __init__(self, X, y, max_features):\n        self.X = torch.tensor(X, dtype=torch.float32)\n        self.y = torch.tensor(list(y), dtype=torch.long)\n    def __len__(self): return len(self.y)\n    def __getitem__(self, index): return self.X[index], self.y[index]\n\ntrain_ds = SpamDataset(X_train_vec, y_train.tolist(), max_features)\ntest_ds = SpamDataset(X_test_vec, y_test.tolist(), max_features)\ntrain_loader = DataLoader(train_ds, batch_size=4, shuffle=True, num_workers=0)\ntest_loader = DataLoader(test_ds, batch_size=4, shuffle=False, num_workers=0)\ninput_dim = X_train_vec.shape[1]\nmodel = nn.Sequential(nn.Linear(input_dim, 1024), nn.ReLU(), nn.Linear(1024, 2))\noptimizer = torch.optim.SGD(model.parameters(), lr=0.01)\nscheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=10, gamma=0.7)\ncriterion = nn.CrossEntropyLoss()\nprint(next(iter(train_loader))[0].shape, input_dim)'''),
       md('## 3. 训练、评估和预测'),
       code('''for epoch in range(2):  # 教学冒烟规模，不是任务书规定轮数\n    model.train()\n    for X, y in train_loader:\n        optimizer.zero_grad()\n        outputs = model(X)\n        loss = criterion(outputs, y)\n        loss.backward(); optimizer.step()\n    scheduler.step()\n\nmodel.eval(); y_true=[]; y_pred=[]; y_prob=[]\nwith torch.no_grad():\n    for X, y in test_loader:\n        logits = model(X); probs = torch.softmax(logits, dim=1)\n        y_true.extend(y.tolist()); y_pred.extend(logits.argmax(dim=1).tolist()); y_prob.extend(probs[:,1].tolist())\nprint(confusion_matrix(y_true, y_pred))\nprint('synthetic ROC-AUC:', roc_auc_score(y_true, y_prob))'''),
       code('''def predict_message(text):\n    cleaned = ' '.join(text.split())\n    vec = vectorizer.transform([cleaned]).toarray()\n    x = torch.tensor(vec, dtype=torch.float32)\n    model.eval()\n    with torch.no_grad():\n        return int(model(x).argmax(dim=1).item())\nprint(predict_message('claim your free prize now'))'''),
       md('## 4. 自查\n- 训练集`fit_transform`，测试集只能`transform`，不让测试词表泄漏。\n- `shuffle=True`只用于训练Loader；测试集不打乱。\n- AUC第二个参数使用正类概率，不是类别编号。\n- 这个小数据集与短训练只验证代码链路，不可当作模型效果或官方训练结果。')]
      created.append(add_doc_release(m2,'module2',2,'职工组模块二：垃圾短信分类','职工组训练/模块二_短信分类','01_职工组模块二训练.ipynb',cells,['TSV','TF-IDF','PyTorch Dataset','DataLoader','MLP','ROC-AUC']))
    m3='sample-worker-m3-v1'
    if m3 not in existing:
      src=RELEASES/'sample-student-m3-v1-v2-inline'
      dst=RELEASES/m3
      shutil.copytree(src,dst)
      (dst / 'README.md').write_text('''# 职工组样题 · 模块三：银行卡号检测（校内功能复刻版）\n\n依据2026年江苏省人工智能工程技术人员职业技能大赛职工组样题模块三任务要求制作。任务内容与学生组对应模块相同。数据为合成教学数据，卡号为虚构数字，非官方原始文件。\n\n## 训练任务\n打开 **模块三_银行卡号识别_职工版.ipynb**，按顺序补全8处`____`（编号<1>～<8>），运行单元格并检查结果。\n\n## 注意\n- `data/`目录与Notebook需保持同一目录。\n- 每完成一步及时保存并保留输出。\n- 本Notebook是留空练习，没有参考答案和自动评分；教师可按官方任务书要求核验。\n''', encoding='utf-8')
      old_nb = dst / '模块三_银行卡号识别_学生版.ipynb'
      new_nb = dst / '模块三_银行卡号识别_职工版.ipynb'
      if old_nb.exists(): old_nb.rename(new_nb)
      for nb in dst.rglob('*.ipynb'):
        raw=nb.read_text(encoding='utf-8').replace('sample-student-m3-v1-v2-inline','sample-worker-m3-v1')
        d=json.loads(raw)
        for c in d.get('cells',[]):
          s=c.get('source',[])
          text=''.join(s) if isinstance(s,list) else s
          text=text.replace('学生组样题','职工组样题').replace('学生组', '职工组')
          c['source']=text.splitlines(keepends=True) if isinstance(s,list) else text
        nb.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
      created.append({'release_id':m3,'module':'module3','day':13,'title':'职工组模块三：银行卡号检测','description':'职工组PDF模块三与学生组任务要求一致；使用合成教学数据，独立下发，不是官方 task3.tar。',
       'version':'1','destination':'职工组训练/模块三_银行卡检测','groups':['worker'],'knowledge_points':['二值化','轮廓','ROI','形态学','Sobel','模板匹配'],
       'prerequisites':[],'notebooks':['模块三_银行卡号识别_职工版.ipynb'],'datasets':['data/card_demo_01.png','data/digits_template.png'],'estimated_minutes':180,'difficulty':'进阶',
       'quality_gates':[{'result':'UNVERIFIED','reason':'课程由已验证学生组公开教学样题复制改组；职工组端到端下发/审核尚待验收。'}],
       'published':False,'approval_note':'开发候选，未授权生产发布；职工组账号/下发过滤需随Portal+Hub代码一起部署。'})
    for entry in created:
      entry['checksum'] = tree_checksum(str(RELEASES / entry['release_id']))
      entries.append(entry)
    MANIFEST.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('created', [e['release_id'] for e in created])

if __name__=='__main__': build()
