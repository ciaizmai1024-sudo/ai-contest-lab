
# 从 Java / iOS 开发迁移到 Python AI 竞赛

你已有 Java 和 iOS 开发经验，很多概念并不陌生。建议重点适应 Python 的语法简洁性，以及 AI 库的张量/数组接口。

## 1. 常见数据结构对照

| Java | Python | 用途 |
|---|---|---|
| `ArrayList<T>` | `list` | 可变长度列表 |
| `HashMap<K,V>` | `dict` | 键值映射 |
| `HashSet<T>` | `set` | 去重、快速成员判断 |
| `String` | `str` | 字符串 |
| `null` | `None` / Pandas 中的 `NaN` | 空值 |
| 二维数组 / 表格 | `pandas.DataFrame` | 行列数据 |
| `double[]` | `numpy.ndarray` | 数值数组 |

## 2. 语法迁移

### 列表拼接
Java:
```java
List<String> all = new ArrayList<>();
all.addAll(a);
all.addAll(b);
```

Python:
```python
all_data = a + b
```

### 遍历
Java:
```java
for (String item : items) {
    System.out.println(item);
}
```

Python:
```python
for item in items:
    print(item)
```

### 列表推导式
Python:
```python
squares = [x * x for x in range(5)]
```
可理解为“遍历 range(5)，每次计算 x*x，并把结果放进新列表”。

### lambda
```python
df["length"] = df["text"].apply(lambda x: len(x.split()))
```
这里的 `lambda x: ...` 是一个匿名函数；`apply` 会把它应用到 Series 的每个元素。

## 3. 面向对象迁移到 PyTorch Dataset

Java 类通常有构造方法和成员方法：
```java
class Item {
    private int value;
    public Item(int value) { this.value = value; }
}
```

Python:
```python
class Item:
    def __init__(self, value):
        self.value = value
```

PyTorch 的 `Dataset` 是继承已有类并实现约定方法：
```python
class MyDataset(Dataset):
    def __init__(self, features, labels):
        self.features = features
        self.labels = labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, index):
        return self.features[index], self.labels[index]
```
- `self` 类似 Java 的 `this`。
- `__init__` 类似构造方法。
- `__len__` 告诉 DataLoader 数据集有多少条。
- `__getitem__` 告诉 DataLoader 如何取第 index 条。

## 4. NumPy 与 PyTorch 的区别

- `numpy.ndarray`：通用数值数组，适合数据处理。
- `torch.Tensor`：PyTorch 张量，可在 GPU 上运算，并支持自动求导。
- `torch.tensor(array).to(device)`：把 NumPy 数组转为张量并移动到 CPU/GPU。
- `model(inputs)`：调用模型完成前向计算。

可以先把 NumPy 理解成“AI 计算前的数据容器”，把 Tensor 理解成“模型训练时的数据容器”。

## 5. OpenCV 与 iOS 图像处理经验

如果你做过 iOS 图片处理，已经熟悉图像尺寸、像素、通道等概念。OpenCV 的核心差异是：
- 图像通常由 NumPy 数组表示；
- OpenCV 默认彩色通道顺序是 BGR，而 UIKit/多数图形 API 常见语境是 RGB；
- 灰度图一般是二维数组；
- `cv2.resize` 的尺寸参数是 `(width, height)`；
- `cv2.cvtColor` 用于颜色空间转换。

## 6. 竞赛最值得熟练的 Python 写法

```python
# 读取 CSV
df = pd.read_csv("data.csv")

# 取一列
texts = df["text"]

# 缺失值统计
df.isnull().sum()

# 填补空值
df["text"] = df["text"].fillna("")

# 去重
df = df.drop_duplicates(subset="text", keep="first")

# 应用函数
df["clean"] = df["text"].apply(lambda x: x.lower())

# 列表推导式
tokens = [word for word in words if word not in stop_words]

# 训练数据迭代
for inputs, labels in train_loader:
    ...

# OpenCV 图像处理
_, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
```

建议先把这些语句练到能不看资料写出，再学习更复杂的 AI 算法。
