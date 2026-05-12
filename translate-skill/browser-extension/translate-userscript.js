// ==UserScript==
// @name         网页文本翻译助手
// @namespace    http://tampermonkey.net/
// @version      1.0
// @description  在任何网页上选取文本进行翻译，支持多种翻译服务
// @author       AI Assistant
// @match        *://*/*
// @grant        GM_xmlhttpRequest
// @grant        GM_setClipboard
// @grant        GM_registerMenuCommand
// @connect      libretranslate.de
// @connect      translate.argosopentech.com
// @connect      localhost
// @run-at       document-end
// ==/UserScript==

(function() {
    'use strict';

    // ==================== 配置 ====================
    const CONFIG = {
        // 翻译服务配置
        provider: 'libretranslate', // 'libretranslate', 'google', 'deepl', 'custom'
        targetLanguage: 'zh',        // 目标语言
        sourceLanguage: 'auto',     // 源语言 (auto = 自动检测)

        // LibreTranslate 镜像列表
        libretranslateMirrors: [
            'https://libretranslate.de/translate',
            'https://translate.argosopentech.com/translate',
            'https://libretranslate.pussthecat.org/translate',
            'https://translate.terraprint.co/translate'
        ],

        // 自定义API配置 (如果使用自定义服务)
        customApiUrl: 'http://localhost:5000/translate',

        // UI配置
        shortcutKey: 'T',           // 快捷键 (按住Alt+T翻译选中文本)
        showIcon: true,             // 是否显示翻译图标
        iconPosition: 'cursor',     // 'cursor' 或 'fixed'

        // 样式配置
        theme: 'auto',              // 'light', 'dark', 'auto'
        maxTextLength: 5000         // 最大翻译文本长度
    };

    // ==================== 样式 ====================
    const STYLES = `
        .translate-popup {
            position: fixed;
            background: var(--bg-color, #ffffff);
            border: 1px solid var(--border-color, #e0e0e0);
            border-radius: 8px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.15);
            padding: 16px;
            max-width: 400px;
            max-height: 300px;
            overflow-y: auto;
            z-index: 999999;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            font-size: 14px;
            line-height: 1.6;
            color: var(--text-color, #333333);
            transition: opacity 0.2s;
        }
        .translate-popup.dark {
            --bg-color: #2d2d2d;
            --border-color: #444444;
            --text-color: #e0e0e0;
        }
        .translate-popup-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
            padding-bottom: 8px;
            border-bottom: 1px solid var(--border-color, #e0e0e0);
        }
        .translate-popup-title {
            font-weight: 600;
            font-size: 13px;
            color: #666;
        }
        .translate-popup-close {
            background: none;
            border: none;
            cursor: pointer;
            font-size: 18px;
            color: #999;
            padding: 0;
            width: 24px;
            height: 24px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 4px;
            transition: all 0.2s;
        }
        .translate-popup-close:hover {
            background: rgba(0,0,0,0.1);
            color: #333;
        }
        .translate-popup-source {
            font-size: 12px;
            color: #888;
            margin-bottom: 8px;
            font-style: italic;
        }
        .translate-popup-result {
            font-size: 14px;
            line-height: 1.8;
        }
        .translate-popup-loading {
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
            color: #888;
        }
        .translate-popup-error {
            color: #e74c3c;
            padding: 10px;
            background: rgba(231, 76, 60, 0.1);
            border-radius: 4px;
        }
        .translate-popup-actions {
            display: flex;
            gap: 8px;
            margin-top: 12px;
            padding-top: 12px;
            border-top: 1px solid var(--border-color, #e0e0e0);
        }
        .translate-popup-btn {
            padding: 6px 12px;
            border: 1px solid var(--border-color, #e0e0e0);
            background: var(--bg-color, #ffffff);
            border-radius: 4px;
            cursor: pointer;
            font-size: 12px;
            transition: all 0.2s;
        }
        .translate-popup-btn:hover {
            background: rgba(0,0,0,0.05);
        }
        .translate-popup-btn.primary {
            background: #4a90d9;
            color: white;
            border-color: #4a90d9;
        }
        .translate-popup-btn.primary:hover {
            background: #357abd;
        }
        .translate-icon {
            position: absolute;
            width: 28px;
            height: 28px;
            background: #4a90d9;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            box-shadow: 0 2px 8px rgba(74, 144, 217, 0.4);
            z-index: 999998;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .translate-icon:hover {
            transform: scale(1.1);
            box-shadow: 0 4px 12px rgba(74, 144, 217, 0.5);
        }
        .translate-icon svg {
            width: 16px;
            height: 16px;
            fill: white;
        }
        .translate-spinner {
            width: 20px;
            height: 20px;
            border: 2px solid #e0e0e0;
            border-top-color: #4a90d9;
            border-radius: 50%;
            animation: translate-spin 1s linear infinite;
        }
        @keyframes translate-spin {
            to { transform: rotate(360deg); }
        }
        .translate-toast {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: #333;
            color: white;
            padding: 12px 20px;
            border-radius: 6px;
            font-size: 13px;
            z-index: 999999;
            animation: translate-slide-in 0.3s ease;
        }
        @keyframes translate-slide-in {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
    `;

    // ==================== 工具函数 ====================
    function injectStyles() {
        if (document.getElementById('translate-userscript-styles')) return;
        const style = document.createElement('style');
        style.id = 'translate-userscript-styles';
        style.textContent = STYLES;
        document.head.appendChild(style);
    }

    function getSelectedText() {
        const selection = window.getSelection();
        return selection.toString().trim();
    }

    function getSelectionCoords() {
        const selection = window.getSelection();
        if (!selection.rangeCount) return null;
        const range = selection.getRangeAt(0);
        const rect = range.getBoundingClientRect();
        return {
            x: rect.left + rect.width / 2,
            y: rect.top
        };
    }

    function showToast(message) {
        const toast = document.createElement('div');
        toast.className = 'translate-toast';
        toast.textContent = message;
        document.body.appendChild(toast);
        setTimeout(() => toast.remove(), 3000);
    }

    // ==================== 翻译功能 ====================
    async function translateWithLibreTranslate(text, source, target) {
        const errors = [];

        for (const url of CONFIG.libretranslateMirrors) {
            try {
                const response = await fetch(url, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                    body: new URLSearchParams({
                        q: text,
                        source: source === 'auto' ? 'auto' : source,
                        target: target,
                        format: 'text'
                    })
                });

                if (!response.ok) {
                    errors.push(`${url}: HTTP ${response.status}`);
                    continue;
                }

                const data = await response.json();

                if (data.translatedText) {
                    return {
                        success: true,
                        translation: data.translatedText,
                        detectedSource: data.detectedLanguage?.language,
                        confidence: data.detectedLanguage?.confidence
                    };
                } else if (data.error) {
                    errors.push(`${url}: ${data.error}`);
                }
            } catch (error) {
                errors.push(`${url}: ${error.message}`);
            }
        }

        throw new Error(`所有翻译服务都失败了:\n${errors.join('\n')}`);
    }

    async function translateWithCustomAPI(text, source, target) {
        const response = await fetch(CONFIG.customApiUrl, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                text: text,
                source: source,
                target: target
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const data = await response.json();

        if (data.success) {
            return {
                success: true,
                translation: data.translation,
                detectedSource: data.detected_source
            };
        } else {
            throw new Error(data.error || '翻译失败');
        }
    }

    async function translateText(text) {
        if (!text || text.length > CONFIG.maxTextLength) {
            throw new Error(text ? '文本太长' : '没有文本');
        }

        switch (CONFIG.provider) {
            case 'libretranslate':
                return await translateWithLibreTranslate(text, CONFIG.sourceLanguage, CONFIG.targetLanguage);
            case 'custom':
                return await translateWithCustomAPI(text, CONFIG.sourceLanguage, CONFIG.targetLanguage);
            default:
                throw new Error('不支持的翻译服务');
        }
    }

    // ==================== UI组件 ====================
    function createPopup(x, y) {
        const popup = document.createElement('div');
        popup.className = 'translate-popup';

        // 检测主题
        if (CONFIG.theme === 'dark' || (CONFIG.theme === 'auto' && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
            popup.classList.add('dark');
        }

        // 调整位置避免超出屏幕
        const rect = {
            width: 400,
            height: 200
        };

        let left = x - rect.width / 2;
        let top = y - rect.height - 10;

        if (left < 10) left = 10;
        if (left + rect.width > window.innerWidth - 10) {
            left = window.innerWidth - rect.width - 10;
        }
        if (top < 10) {
            top = y + 20;
        }

        popup.style.left = `${left}px`;
        popup.style.top = `${top}px`;

        return popup;
    }

    function showTranslationPopup(text, x, y) {
        // 关闭已存在的弹窗
        closePopup();

        const popup = createPopup(x, y);
        popup.id = 'translate-popup-active';

        // 头部
        const header = document.createElement('div');
        header.className = 'translate-popup-header';

        const title = document.createElement('span');
        title.className = 'translate-popup-title';
        title.textContent = '翻译中...';

        const closeBtn = document.createElement('button');
        closeBtn.className = 'translate-popup-close';
        closeBtn.innerHTML = '×';
        closeBtn.onclick = closePopup;

        header.appendChild(title);
        header.appendChild(closeBtn);
        popup.appendChild(header);

        // 加载动画
        const loading = document.createElement('div');
        loading.className = 'translate-popup-loading';
        loading.innerHTML = '<div class="translate-spinner"></div>';
        popup.appendChild(loading);

        document.body.appendChild(popup);

        // 执行翻译
        translateText(text).then(result => {
            loading.remove();

            // 更新标题
            const detectedLang = result.detectedSource ?
                ` (${getLanguageName(result.detectedSource)})` : '';
            title.textContent = `翻译结果${detectedLang}`;

            // 原文
            const sourceDiv = document.createElement('div');
            sourceDiv.className = 'translate-popup-source';
            sourceDiv.textContent = text.substring(0, 100) + (text.length > 100 ? '...' : '');
            popup.appendChild(sourceDiv);

            // 译文
            const resultDiv = document.createElement('div');
            resultDiv.className = 'translate-popup-result';
            resultDiv.textContent = result.translation;
            popup.appendChild(resultDiv);

            // 操作按钮
            const actions = document.createElement('div');
            actions.className = 'translate-popup-actions';

            const copyBtn = document.createElement('button');
            copyBtn.className = 'translate-popup-btn';
            copyBtn.textContent = '复制';
            copyBtn.onclick = () => {
                navigator.clipboard.writeText(result.translation);
                showToast('已复制到剪贴板');
            };

            const closeBtn2 = document.createElement('button');
            closeBtn2.className = 'translate-popup-btn primary';
            closeBtn2.textContent = '关闭';
            closeBtn2.onclick = closePopup;

            actions.appendChild(copyBtn);
            actions.appendChild(closeBtn2);
            popup.appendChild(actions);

        }).catch(error => {
            loading.remove();
            title.textContent = '翻译失败';

            const errorDiv = document.createElement('div');
            errorDiv.className = 'translate-popup-error';
            errorDiv.textContent = error.message;
            popup.appendChild(errorDiv);
        });
    }

    function closePopup() {
        const popup = document.getElementById('translate-popup-active');
        if (popup) {
            popup.remove();
        }
    }

    function showTranslateIcon(x, y) {
        removeTranslateIcon();

        const icon = document.createElement('div');
        icon.className = 'translate-icon';
        icon.id = 'translate-icon-active';
        icon.innerHTML = `
            <svg viewBox="0 0 24 24">
                <path d="M12.87 15.07l-2.54-2.51.03-.03c1.74-1.94 2.98-4.17 3.71-6.53H17V4h-7V2H8v2H1v1.99h11.17C11.5 7.92 10.44 9.75 9 11.35 8.07 10.32 7.3 9.19 6.69 8h-2c.73 1.63 1.73 3.17 2.98 4.56l-5.09 5.02L4 19l5-5 3.11 3.11.76-2.04zM18.5 10h-2L12 22h2l1.12-3h4.75L21 22h2l-4.5-12zm-2.62 7l1.62-4.33L19.12 17h-3.24z"/>
            </svg>
        `;

        icon.style.left = `${x}px`;
        icon.style.top = `${y - 35}px`;

        icon.onclick = (e) => {
            e.stopPropagation();
            const text = getSelectedText();
            if (text) {
                showTranslationPopup(text, x, y);
            }
            removeTranslateIcon();
        };

        document.body.appendChild(icon);
    }

    function removeTranslateIcon() {
        const icon = document.getElementById('translate-icon-active');
        if (icon) {
            icon.remove();
        }
    }

    function getLanguageName(code) {
        const names = {
            'zh': '中文',
            'en': '英文',
            'ja': '日语',
            'ko': '韩语',
            'fr': '法语',
            'de': '德语',
            'es': '西班牙语',
            'ru': '俄语'
        };
        return names[code] || code;
    }

    // ==================== 事件监听 ====================
    function init() {
        injectStyles();

        // 鼠标释放时显示翻译图标
        if (CONFIG.showIcon) {
            document.addEventListener('mouseup', (e) => {
                setTimeout(() => {
                    const text = getSelectedText();
                    if (text && text.length > 0) {
                        const coords = getSelectionCoords();
                        if (coords) {
                            showTranslateIcon(coords.x, coords.y);
                        }
                    } else {
                        removeTranslateIcon();
                    }
                }, 10);
            });
        }

        // 点击其他地方关闭弹窗
        document.addEventListener('click', (e) => {
            if (!e.target.closest('.translate-popup') && !e.target.closest('.translate-icon')) {
                closePopup();
            }
        });

        // 快捷键支持 (Alt+T)
        document.addEventListener('keydown', (e) => {
            if (e.altKey && e.key.toLowerCase() === CONFIG.shortcutKey.toLowerCase()) {
                e.preventDefault();
                const text = getSelectedText();
                if (text) {
                    const coords = getSelectionCoords();
                    if (coords) {
                        showTranslationPopup(text, coords.x, coords.y);
                    }
                }
            }
        });

        console.log('[翻译助手] 已加载');
    }

    // 等待页面加载完成
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
