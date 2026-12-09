package com.instakill.infrastructure.config;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;

/** Logs the name of this backend instance on every request (used to verify load balancing). */
@Component
public class InstanceLoggingFilter extends OncePerRequestFilter {

    private static final Logger log = LoggerFactory.getLogger(InstanceLoggingFilter.class);

    private final String instanceName;

    public InstanceLoggingFilter(@Value("${INSTANCE_NAME:local}") String instanceName) {
        this.instanceName = instanceName;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain chain)
            throws ServletException, IOException {
        log.info("[{}] handling {} {}", instanceName, request.getMethod(), request.getRequestURI());
        chain.doFilter(request, response);
    }
}
