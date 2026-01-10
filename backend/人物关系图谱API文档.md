# 📊 人物关系图谱 API 使用指南

## API 信息

- **端点**: `POST /api/books/relationship-graph`
- **功能**: 生成书籍中人物的关系图谱数据
- **对应 Coze 工作流**: `role_relation_figure`

## 请求格式

```json
{
  "book_name": "三体",
  "author": "刘慈欣",
  "user_id": "可选-用户ID"
}
```

## 响应格式

```json
{
  "success": true,
  "message": "人物关系图谱生成成功",
  "data": {
    "graph": {
      "人物节点": [
        {
          "姓名": "叶文洁",
          "身份": "天体物理学家，红岸基地成员，三体组织统帅"
        },
        {
          "姓名": "汪淼",
          "身份": "纳米材料科学家，参与"古筝计划""
        }
      ],
      "人物关系": [
        {
          "人物A": "叶文洁",
          "关系": "启发",
          "人物B": "罗辑"
        },
        {
          "人物A": "史强",
          "关系": "保护与协作",
          "人物B": "汪淼"
        }
      ]
    },
    "conversation_id": "xxx"
  }
}
```

## 使用示例

### cURL
```bash
curl -X POST 'http://localhost:8000/api/books/relationship-graph' \
  -H 'Content-Type: application/json' \
  -d '{
    "book_name": "三体",
    "author": "刘慈欣"
  }'
```

### Python
```python
import requests

response = requests.post(
    'http://localhost:8000/api/books/relationship-graph',
    json={
        'book_name': '三体',
        'author': '刘慈欣'
    }
)

data = response.json()
if data['success']:
    graph = data['data']['graph']
    nodes = graph['人物节点']
    edges = graph['人物关系']
    
    print(f'找到 {len(nodes)} 个人物')
    print(f'找到 {len(edges)} 条关系')
```

### JavaScript
```javascript
fetch('http://localhost:8000/api/books/relationship-graph', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    book_name: '三体',
    author: '刘慈欣'
  })
})
.then(res => res.json())
.then(data => {
  if (data.success) {
    const { 人物节点, 人物关系 } = data.data.graph;
    console.log('人物数量:', 人物节点.length);
    console.log('关系数量:', 人物关系.length);
  }
});
```

## 前端绘图示例

### 使用 ECharts
```javascript
// 转换为 ECharts 格式
const nodes = graph.人物节点.map((node, index) => ({
  id: index,
  name: node.姓名,
  category: node.身份.split('，')[0],
  symbolSize: 50
}));

const links = graph.人物关系.map(edge => {
  const sourceIdx = graph.人物节点.findIndex(n => n.姓名 === edge.人物A);
  const targetIdx = graph.人物节点.findIndex(n => n.姓名 === edge.人物B);
  return {
    source: sourceIdx,
    target: targetIdx,
    label: edge.关系
  };
});

// ECharts 配置
const option = {
  series: [{
    type: 'graph',
    layout: 'force',
    data: nodes,
    links: links,
    force: {
      repulsion: 100
    }
  }]
};
```

### 使用 D3.js
```javascript
// 转换为 D3 格式
const nodes = graph.人物节点.map(node => ({
  id: node.姓名,
  name: node.姓名,
  group: node.身份.split('，')[0]
}));

const links = graph.人物关系.map(edge => ({
  source: edge.人物A,
  target: edge.人物B,
  value: edge.关系
}));

// D3 力导向图
const simulation = d3.forceSimulation(nodes)
  .force("link", d3.forceLink(links).id(d => d.id))
  .force("charge", d3.forceManyBody())
  .force("center", d3.forceCenter(width / 2, height / 2));
```

## 响应时间

- **通常**: 30-50 秒
- **复杂书籍**: 可能需要 60-90 秒
- 建议设置客户端超时为 120 秒

## 错误处理

```javascript
try {
  const response = await fetch('http://localhost:8000/api/books/relationship-graph', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ book_name: '三体', author: '刘慈欣' })
  });
  
  const data = await response.json();
  
  if (!data.success) {
    console.error('生成失败:', data.message);
    return;
  }
  
  // 检查是否返回了原始文本（Bot 未能生成结构化数据）
  if (data.data.graph.raw_text) {
    console.warn('返回了原始文本，而非结构化数据');
    console.log(data.data.graph.raw_text);
  } else {
    // 正常处理结构化数据
    renderGraph(data.data.graph);
  }
  
} catch (error) {
  console.error('API 调用失败:', error);
}
```

## 支持的书籍类型

- ✅ 经典文学作品（红楼梦、三体等）
- ✅ 现代小说
- ✅ 历史传记
- ⚠️ 非常冷门的书籍可能返回原始文本而非结构化数据

## 性能优化建议

1. **缓存结果**: 相同书籍的关系图谱可以缓存
2. **异步处理**: 如果前端需要，可以改为异步任务模式
3. **懒加载**: 大型关系图可以分批加载节点

## 测试命令

```bash
# 快速测试
curl -X POST 'http://localhost:8000/api/books/relationship-graph' \
  -H 'Content-Type: application/json' \
  -d '{"book_name": "三体", "author": "刘慈欣"}' \
  | python3 -m json.tool

# 查看统计信息
curl -s -X POST 'http://localhost:8000/api/books/relationship-graph' \
  -H 'Content-Type: application/json' \
  -d '{"book_name": "红楼梦"}' \
  | python3 -c "
import sys, json
data = json.load(sys.stdin)
graph = data['data']['graph']
print(f'人物: {len(graph[\"人物节点\"])} 个')
print(f'关系: {len(graph[\"人物关系\"])} 条')
"
```

## API 文档

完整的 API 文档请访问: http://localhost:8000/docs

在文档中可以:
- 查看完整的请求/响应示例
- 在线测试 API
- 查看所有参数说明

---

**创建时间**: 2025-12-20  
**API 版本**: v1.0  
**状态**: ✅ 生产可用

