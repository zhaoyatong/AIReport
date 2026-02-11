// config.js
const Config = {
  // 开发环境配置
  development: {
    baseURL: 'http://127.0.0.1:5462/api',
    timeout: 100000,
    debug: true
  },
  // 生产环境配置
  production: {
    baseURL: '/api',
    timeout: 100000,
    debug: false
  }
};

// 自动检测环境
const getEnvironment = () => {
  const hostname = window.location.hostname;
  if (hostname === 'localhost' || hostname === '127.0.0.1' || hostname === '') {
    return 'development';
  }
  return 'production';
};

// 导出当前环境配置
const currentEnv = getEnvironment();
const AppConfig = Config[currentEnv];

// 全局可用
window.AppConfig = AppConfig;