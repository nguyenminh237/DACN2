package com.rinminh.backend_app.voice.client;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration(proxyBeanMethods = false)
public class VoiceProviderConfiguration {
    @Bean
    VoiceParserClient voiceParserClient(ObjectMapper json,
            @Value("${app.voice.provider:stub}") String provider,
            @Value("${app.voice.groq.api-key:}") String key,
            @Value("${app.voice.groq.stt-model:whisper-large-v3}") String sttModel,
            @Value("${app.voice.groq.llm-model:openai/gpt-oss-20b}") String llmModel,
            @Value("${app.voice.groq.request-timeout-millis:12000}") long timeout) {
        return switch (provider) {
            case "stub" -> new UnavailableVoiceParserClient();
            case "groq" -> new GroqVoiceParserClient(json, key, sttModel, llmModel, timeout);
            default -> throw new IllegalStateException("VOICE_PROVIDER must be stub or groq.");
        };
    }
}
