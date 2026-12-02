"use client";

import React, { useState, useMemo } from "react";
import ReactMarkdown from "react-markdown";
import { Copy, Check } from "lucide-react";

interface MarkdownRendererProps {
  content: string;
  className?: string;
}

function stripEmojis(text: string): string {
  if (!text) return "";
  return text
    .replace(
      /([\u2700-\u27BF]|[\uE000-\uF8FF]|\uD83C[\uDC00-\uDFFF]|\uD83D[\uDC00-\uDFFF]|[\u2011-\u26FF]|\uD83E[\uDD10-\uDDFF])/g,
      ""
    )
    .replace(/[^\S\r\n]{2,}/g, " ");
}

export function MarkdownRenderer({ content, className = "" }: MarkdownRendererProps) {
  const cleanContent = useMemo(() => stripEmojis(content), [content]);

  return (
    <div className={`prose-neutral max-w-none text-[var(--mz-text)] space-y-4 ${className}`}>
      <ReactMarkdown
        components={{
          h1: ({ children }) => (
            <div className="pb-3 mb-5 border-b border-[var(--mz-rule-subtle)]">
              <h1 className="font-abhaya text-2xl sm:text-3xl font-bold text-[var(--mz-text-strong)] tracking-tight leading-tight">
                {children}
              </h1>
            </div>
          ),
          h2: ({ children }) => (
            <h2 className="font-abhaya text-xl sm:text-2xl font-bold text-[var(--mz-text-strong)] mt-6 mb-3 pt-3 border-t border-[var(--mz-rule-subtle)]/40 flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-[var(--mz-gold)] inline-block shrink-0" />
              <span>{children}</span>
            </h2>
          ),
          h3: ({ children }) => (
            <div className="mt-6 mb-3 pt-2">
              <h3 className="text-xs sm:text-sm font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)] flex items-center gap-2">
                <span>{children}</span>
              </h3>
            </div>
          ),
          h4: ({ children }) => (
            <h4 className="text-xs sm:text-[13px] font-bold text-[var(--mz-text-strong)] mt-4 mb-2 flex items-center gap-2 bg-[var(--mz-subtle)] px-3 py-2 rounded-xl border border-[var(--mz-rule-subtle)]">
              <span>{children}</span>
            </h4>
          ),
          p: ({ children }) => (
            <p className="text-sm sm:text-[14.5px] leading-relaxed text-[var(--mz-text)] mb-3 select-text">
              {children}
            </p>
          ),
          strong: ({ children }) => (
            <strong className="font-bold text-[var(--mz-text-strong)]">
              {children}
            </strong>
          ),
          em: ({ children }) => (
            <em className="italic text-[var(--mz-muted)] font-serif">
              {children}
            </em>
          ),
          blockquote: ({ children }) => (
            <blockquote className="my-4 p-4 sm:p-5 rounded-2xl bg-[var(--mz-subtle)] border-l-4 border-[var(--mz-gold)] font-abhaya text-lg sm:text-xl italic text-[var(--mz-text-strong)] leading-relaxed shadow-xs relative">
              <span className="text-3xl text-[var(--mz-gold)]/30 font-serif absolute -top-1 left-2 pointer-events-none select-none">“</span>
              <div className="relative z-10 pl-2">
                {children}
              </div>
            </blockquote>
          ),
          ul: ({ children }) => (
            <ul className="space-y-2 my-3 pl-1">
              {children}
            </ul>
          ),
          ol: ({ children }) => (
            <ol className="space-y-2.5 my-3 pl-1 list-decimal list-inside">
              {children}
            </ol>
          ),
          li: ({ children }) => (
            <li className="text-sm sm:text-[14px] leading-relaxed text-[var(--mz-text)] flex items-start gap-2.5">
              <span className="w-1.5 h-1.5 rounded-full bg-[var(--mz-gold)] mt-2 shrink-0" />
              <div className="flex-1">{children}</div>
            </li>
          ),
          hr: () => (
            <hr className="my-6 border-t border-[var(--mz-rule-subtle)]" />
          ),
          code: ({ children, className }) => {
            const isInline = !className && typeof children === "string" && !children.includes("\n");
            if (isInline) {
              return (
                <code className="px-1.5 py-0.5 rounded-md bg-[var(--mz-subtle)] border border-[var(--mz-rule-subtle)] text-[12px] font-mono font-medium text-[var(--mz-gold-text)]">
                  {children}
                </code>
              );
            }
            return <CodeBlock codeText={String(children).replace(/\n$/, "")} />;
          },
          pre: ({ children }) => (
            <div className="my-4">{children}</div>
          ),
        }}
      >
        {cleanContent}
      </ReactMarkdown>
    </div>
  );
}

function CodeBlock({ codeText }: { codeText: string }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    if (typeof navigator !== "undefined" && navigator.clipboard) {
      navigator.clipboard.writeText(codeText);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="rounded-2xl border border-[var(--mz-rule)] bg-[#0C0D0E] overflow-hidden shadow-md my-3">
      <div className="flex items-center justify-between px-4 py-2.5 border-b border-[var(--mz-rule-subtle)] bg-[#141517]">
        <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-[var(--mz-gold-text)]">
          Template Pronto para Copiar
        </span>
        <button
          type="button"
          onClick={handleCopy}
          className="inline-flex items-center gap-1.5 px-3 py-1 rounded-md bg-white/10 hover:bg-white/15 text-[11px] font-semibold text-white transition-colors cursor-pointer"
        >
          {copied ? (
            <>
              <Check className="w-3 h-3 text-[var(--mz-gold)]" />
              <span>Copiado!</span>
            </>
          ) : (
            <>
              <Copy className="w-3 h-3" />
              <span>Copiar Template</span>
            </>
          )}
        </button>
      </div>
      <div className="p-4 sm:p-5 font-mono text-xs sm:text-[13px] leading-relaxed text-[#ECECEC] whitespace-pre-wrap overflow-x-auto select-text">
        {codeText}
      </div>
    </div>
  );
}
export default MarkdownRenderer;
