/**
 * 主题和颜色方案选择器
 * 支持多种颜色主题（紫、蓝、绿、橙、红、粉等）
 */

const COLOR_SCHEME_KEY = 'color-scheme';

// 可用的颜色主题
const COLOR_SCHEMES = {
  purple: { name: '紫色梦幻', value: 'purple' },
  blue: { name: '海洋蓝', value: 'blue' },
  green: { name: '森林绿', value: 'green' },
  orange: { name: '日落橙', value: 'orange' },
  red: { name: '宝石红', value: 'red' },
  indigo: { name: '午夜靛蓝', value: 'indigo' },
  teal: { name: '青色浪', value: 'teal' },
  pink: { name: '樱花粉', value: 'pink' }
};

/**
 * 获取保存的颜色方案
 */
function getSavedColorScheme() {
  return localStorage.getItem(COLOR_SCHEME_KEY) || 'purple';
}

/**
 * 应用颜色方案
 */
function applyColorScheme(scheme) {
  // 验证方案有效性
  if (!COLOR_SCHEMES[scheme]) {
    scheme = 'purple'; // 默认方案
  }

  // 设置data属性
  document.documentElement.setAttribute('data-color-scheme', scheme);
  document.body.setAttribute('data-color-scheme', scheme);

  // 保存到localStorage
  localStorage.setItem(COLOR_SCHEME_KEY, scheme);

  // 触发自定义事件，方便其他脚本监听
  window.dispatchEvent(new CustomEvent('colorSchemeChanged', { detail: { scheme } }));
}



/**
 * 初始化主题选择器
 * 只处理颜色方案，暗黑模式由 darkMode.js 单独管理
 */
function initThemeSelector() {
  // 应用保存的颜色方案
  const savedScheme = getSavedColorScheme();
  applyColorScheme(savedScheme);

  // 为颜色选择器添加事件
  const colorButtons = document.querySelectorAll('[data-color-scheme]');
  colorButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      const scheme = btn.getAttribute('data-color-scheme');
      applyColorScheme(scheme);

      // 更新活跃状态
      colorButtons.forEach(b => b.classList.remove('ring-2', 'ring-offset-2', 'ring-primary-500'));
      btn.classList.add('ring-2', 'ring-offset-2', 'ring-primary-500');
    });
  });
}

// 导出函数供外部调用
export {
  initThemeSelector,
  applyColorScheme,
  getSavedColorScheme,
  COLOR_SCHEMES
};

export default {
  initThemeSelector,
  applyColorScheme,
  getSavedColorScheme,
  COLOR_SCHEMES
};
