const apiBase = "http://localhost:8000/api"

async function loadHotspots() {
  const res = await fetch(`${apiBase}/hotspots`)
  return res.json()
}
function renderList(items) {
  const list = document.getElementById('hotlist')
  if (!list) {
    console.error('找不到 hotlist 元素')
    return
  }
  
  list.innerHTML = ''
  
  if (!items || items.length === 0) {
    list.innerHTML = '<div class="empty-state">暂无热点数据</div>'
    return
  }
  
  console.log(`渲染 ${items.length} 条热点数据`)
  
  items.forEach((it, index) => {
    const li = document.createElement('li')
    li.className = 'hotitem'
    li.dataset.id = it.id || ''
    
    // 防御性处理所有字段
    const rid = it.id ? String(it.id).split('_').pop() : (index + 1)
    const platform = it.platform || '未知平台'
    const label = it.label || ''
    
    li.innerHTML = `
      <div class="hot-left">
        <div style="display:flex;align-items:center;gap:12px">
          <div class="hot-rank">#${rid}</div>
          <div style="flex:1">
            <div class="hot-title">${it.title || '无标题'}</div>
            <div class="hot-meta">
              <span class="badge platform-badge">${platform}</span>
              ${label ? `<span class="badge label-badge ${label}">${label}</span>` : ''}
              <span class="exposure">曝光:${formatNumber(it.exposure || 0)}</span>
            </div>
          </div>
        </div>
      </div>
    `
    
    // 添加点击事件
    li.onclick = () => {
      if (it.id) {
        loadDetail(it.id)
      } else {
        console.warn('项目没有ID，无法加载详情')
      }
    }
    
    list.appendChild(li)
  })
  
  // 更新统计信息
  updateStats(items)
}

// 辅助函数：格式化数字
function formatNumber(num) {
  if (num >= 10000) {
    return (num / 10000).toFixed(1) + '万'
  }
  return num.toString()
}

// 更新统计信息
function updateStats(items) {
  const statsElement = document.getElementById('stats-info')
  if (statsElement) {
    const weiboCount = items.filter(item => item.platform === '微博').length
    const avgCommercial = items.reduce((sum, item) => sum + (item.commercial || 0), 0) / items.length
    const avgSocial = items.reduce((sum, item) => sum + (item.social || 0), 0) / items.length
    
    statsElement.innerHTML = `
      <div>总热点数: ${items.length}</div>
      <div>微博热搜: ${weiboCount}个</div>
      <div>平均商业价值: ${avgCommercial.toFixed(2)}</div>
      <div>平均社会价值: ${avgSocial.toFixed(2)}</div>
    `
  }
}

async function loadDetail(id) {
  const res = await fetch(`${apiBase}/hotspots/${id}`)
  const d = await res.json()
  const meta = document.getElementById('meta')
  
  meta.innerHTML = `
    <h3>${d.title} <small>(${d.platform})</small></h3>
    <p>${d.summary || ''}</p>
    <p><a href="${d.link||'#'}" target="_blank">查看原文/搜索</a></p>
  `
  
  // fill platform default
  document.getElementById('platform').value = d.platform || document.getElementById('platform').value
  // store selected id
  meta.dataset.selected = id
}

async function generate() {
  const product = document.getElementById('product').value.trim()
  const productFeatures = document.getElementById('productFeatures').value.trim()
  const platform = document.getElementById('platform').value.trim()
  const model = document.getElementById('model').value  // 获取选择的模型
  const hotspotId = document.getElementById('meta').dataset.selected
  if (!product || !platform) {
    alert('请填写雅诗兰黛产品与平台')
    return
  }
  const res = await fetch(`${apiBase}/generate`, {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify({hotspot_id: hotspotId, product, productFeatures, platform, model})  // 将产品特点和模型参数传递给后端
  })
  const data = await res.json()
  // show source and reasoning if available
  const resultElement = document.getElementById('result')
  const reasoningElement = document.getElementById('reasoning')
  const sourceElement = document.getElementById('gen-source')
  
  resultElement.textContent = data.generated || ''
  reasoningElement.textContent = data.reasoning || ''
  sourceElement.textContent = data.source || 'mock'
  
  // 添加简单的成功反馈
  if (data.generated) {
    resultElement.style.border = '1px solid #a16696'
    setTimeout(() => {
      resultElement.style.border = ''
    }, 2000)
  }
}

document.getElementById('filter').addEventListener('change', async (e)=>{
  const dim = e.target.value
  const items = await loadHotspots()
  
  // 根据选择的维度排序
  if (dim === 'beauty') {
    // 美妆相关性排序
    items.sort((a,b) => (b.beauty_relevance || 0) - (a.beauty_relevance || 0))
  } else if (dim === 'women') {
    // 女性赋能相关度排序
    items.sort((a,b) => (b.women_empowerment || 0) - (a.women_empowerment || 0))
  } else if (dim === 'sustainability') {
    // 可持续发展相关度排序
    items.sort((a,b) => (b.sustainability || 0) - (a.sustainability || 0))
  } else if (dim === 'ingredient') {
    // 成分关注度排序
    items.sort((a,b) => (b.ingredient_focus || 0) - (a.ingredient_focus || 0))
  } else {
    // 原有排序逻辑
    items.sort((a,b) => (b[dim] || 0) - (a[dim] || 0))
  }
  
  renderList(items)
})

document.getElementById('generate').addEventListener('click', generate)
document.getElementById('refresh').addEventListener('click', async ()=>{
  await fetch(`${apiBase}/refresh` , {method:'POST'})
  const items = await loadHotspots()
  renderList(items)
})

// init
loadHotspots().then(renderList)