// 流式响应处理器
class StreamHandler {
    constructor() {
        this.activeStreams = new Map();
        this.eventSource = null;
    }

    // 创建流式连接
    async createStream(url, data, onMessage, onError, onComplete) {
        const controller = new AbortController();
        const streamId = this.generateStreamId();
        
        try {
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data),
                signal: controller.signal
            });

            if (!response.ok) {
                throw new Error(`Stream connection failed: ${response.status}`);
            }

            // 保存流控制器
            this.activeStreams.set(streamId, {
                controller,
                startedAt: Date.now()
            });

            // 处理流式数据
            await this.processStream(response, streamId, onMessage, onError, onComplete);

            return streamId;

        } catch (error) {
            if (error.name !== 'AbortError') {
                onError?.(error);
            }
            throw error;
        }
    }

    // 使用EventSource（SSE）的替代方法
    createEventSource(url, data, onMessage, onError, onOpen, onComplete) {
        // 构建带参数的URL
        const params = new URLSearchParams();
        Object.keys(data).forEach(key => {
            if (data[key] !== undefined && data[key] !== null) {
                params.append(key, data[key]);
            }
        });
        
        const eventSourceUrl = `${url}?${params.toString()}`;
        
        this.eventSource = new EventSource(eventSourceUrl);
        
        this.eventSource.onopen = (event) => {
            console.log('SSE连接已建立', event);
            onOpen?.(event);
        };

        this.eventSource.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                onMessage?.(data);
            } catch (error) {
                console.error('解析SSE消息失败:', error, event.data);
            }
        };

        this.eventSource.onerror = (error) => {
            console.error('SSE连接错误:', error);
            onError?.(error);
            this.closeEventSource();
        };

        // 监听自定义事件
        this.eventSource.addEventListener('done', (event) => {
            try {
                const data = JSON.parse(event.data);
                onComplete?.(data);
            } catch (error) {
                onComplete?.({});
            }
            this.closeEventSource();
        });

        return this.eventSource;
    }

    // 处理流式响应
    async processStream(response, streamId, onMessage, onError, onComplete) {
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';
        let isComplete = false;

        try {
            while (!isComplete) {
                const { done, value } = await reader.read();
                
                if (done) {
                    isComplete = true;
                    onComplete?.({ streamId });
                    this.activeStreams.delete(streamId);
                    break;
                }

                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split('\n');
                buffer = lines.pop() || ''; // 保留未完成的行

                for (const line of lines) {
                    if (line.trim() === '') continue;
                    
                    if (line.startsWith('data: ')) {
                        const dataStr = line.slice(6).trim();
                        
                        if (dataStr === '[DONE]') {
                            isComplete = true;
                            onComplete?.({ streamId });
                            this.activeStreams.delete(streamId);
                            break;
                        }

                        try {
                            const data = JSON.parse(dataStr);
                            onMessage?.(data, streamId);
                        } catch (parseError) {
                            console.warn('解析流数据失败:', parseError, dataStr);
                            // 尝试发送原始数据
                            onMessage?.({ raw: dataStr, error: 'parse_failed' }, streamId);
                        }
                    } else if (line.startsWith('event: ')) {
                        const eventType = line.slice(7).trim();
                        // 处理自定义事件
                        console.log('SSE事件:', eventType);
                    } else if (line.includes(':')) {
                        // 处理其他SSE字段
                        const [field, ...valueParts] = line.split(':');
                        const value = valueParts.join(':').trim();
                        console.log(`SSE字段 ${field}: ${value}`);
                    }
                }
            }
        } catch (error) {
            onError?.(error, streamId);
            this.activeStreams.delete(streamId);
            throw error;
        } finally {
            reader.releaseLock();
        }
    }

    // 中断流
    abortStream(streamId) {
        const stream = this.activeStreams.get(streamId);
        if (stream) {
            stream.controller.abort();
            this.activeStreams.delete(streamId);
            return true;
        }
        return false;
    }

    // 关闭EventSource
    closeEventSource() {
        if (this.eventSource) {
            this.eventSource.close();
            this.eventSource = null;
        }
    }

    // 获取所有活跃流
    getActiveStreams() {
        return Array.from(this.activeStreams.entries()).map(([id, data]) => ({
            id,
            duration: Date.now() - data.startedAt,
            controller: data.controller
        }));
    }

    // 批量中断所有流
    abortAllStreams() {
        const abortedCount = this.activeStreams.size;
        this.activeStreams.forEach(stream => {
            stream.controller.abort();
        });
        this.activeStreams.clear();
        this.closeEventSource();
        return abortedCount;
    }

    // 流健康检查
    async healthCheck(url) {
        try {
            const response = await fetch(url, {
                method: 'HEAD',
                headers: {
                    'Accept': 'text/event-stream'
                }
            });
            
            return {
                ok: response.ok,
                supportsSSE: response.headers.get('content-type')?.includes('text/event-stream'),
                status: response.status,
                headers: Object.fromEntries(response.headers.entries())
            };
        } catch (error) {
            return {
                ok: false,
                error: error.message,
                supportsSSE: false
            };
        }
    }

    // 模拟流式数据（用于测试）
    createMockStream(onMessage, interval = 50, messageCount = 20) {
        const streamId = this.generateStreamId();
        let current = 0;
        
        const mockData = {
            streamId,
            messages: [
                "你好！我是AI助手。",
                "我可以帮你解答各种问题。",
                "有什么我可以帮助你的吗？",
                "比如学习、工作、生活方面的问题。",
                "或者你想聊聊天也可以。",
                "我会尽力提供有用的信息。",
                "请随时告诉我你需要什么帮助。"
            ]
        };

        const intervalId = setInterval(() => {
            if (current < messageCount) {
                const chunk = {
                    message: mockData.messages[current % mockData.messages.length],
                    index: current,
                    total: messageCount,
                    streamId
                };
                
                onMessage?.(chunk);
                current++;
            } else {
                clearInterval(intervalId);
                onComplete?.({ streamId, completed: true });
                this.activeStreams.delete(streamId);
            }
        }, interval);

        this.activeStreams.set(streamId, {
            controller: { abort: () => clearInterval(intervalId) },
            startedAt: Date.now(),
            intervalId
        });

        return streamId;
    }

    // 生成唯一流ID
    generateStreamId() {
        return 'stream_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    // 流统计数据
    getStreamStats() {
        const streams = this.getActiveStreams();
        return {
            activeCount: streams.length,
                    totalDuration: streams.reduce((sum, stream) => sum + stream.duration, 0),
            streams: streams.map(stream => ({
                id: stream.id,
                duration: stream.duration,
                status: 'active'
            }))
        };
    }

    // 重连逻辑
    async reconnectStream(originalStreamId, url, data, onMessage, onError, onComplete, maxRetries = 3) {
        let retries = 0;
        
        const attemptReconnect = async () => {
            try {
                console.log(`尝试重连流 ${originalStreamId}, 重试 ${retries + 1}/${maxRetries}`);
                return await this.createStream(url, data, onMessage, onError, onComplete);
            } catch (error) {
                retries++;
                if (retries < maxRetries) {
                    // 指数退避
                    const delay = Math.min(1000 * Math.pow(2, retries), 10000);
                    await new Promise(resolve => setTimeout(resolve, delay));
                    return attemptReconnect();
                } else {
                    throw new Error(`重连失败，已达最大重试次数: ${maxRetries}`);
                }
            }
        };

        return attemptReconnect();
    }
}

// 全局流处理器实例
window.StreamHandler = new StreamHandler();