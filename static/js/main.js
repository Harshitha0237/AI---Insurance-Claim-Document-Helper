document.addEventListener("DOMContentLoaded", () => {
    // 1. Theme Configuration
    const body = document.body;
    const themeToggleBtn = document.getElementById("themeToggle");
    
    // Load persisted theme
    const savedTheme = localStorage.getItem("claimbuddy-theme") || "light";
    if (savedTheme === "dark") {
        body.classList.add("dark-theme");
        updateThemeToggleUI(true);
    } else {
        updateThemeToggleUI(false);
    }
    
    if (themeToggleBtn) {
        themeToggleBtn.addEventListener("click", () => {
            const isDark = body.classList.toggle("dark-theme");
            localStorage.setItem("claimbuddy-theme", isDark ? "dark" : "light");
            updateThemeToggleUI(isDark);
        });
    }
    
    function updateThemeToggleUI(isDark) {
        if (!themeToggleBtn) return;
        if (isDark) {
            themeToggleBtn.innerHTML = '<i class="fas fa-sun text-warning"></i> <span>Light Mode</span>';
        } else {
            themeToggleBtn.innerHTML = '<i class="fas fa-moon text-primary"></i> <span>Dark Mode</span>';
        }
    }

    // 2. Chatbot Functionality
    const chatForm = document.getElementById("chatForm");
    const chatInput = document.getElementById("chatInput");
    const chatMessages = document.getElementById("chatMessages");
    const micBtn = document.getElementById("micBtn");
    const languageSelect = document.getElementById("languageSelect");
    const activeDocSelect = document.getElementById("activeDocSelect");
    
    // Auto-scroll chat to bottom on load
    if (chatMessages) {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    if (chatForm && chatInput && chatMessages) {
        chatForm.addEventListener("submit", (e) => {
            e.preventDefault();
            const message = chatInput.value.trim();
            if (!message) return;
            
            // Append User Message to UI
            appendMessage(message, "user");
            chatInput.value = "";
            
            // Append Typing Indicator
            const typingIndicator = appendTypingIndicator();
            
            // Collect metadata
            const language = languageSelect ? languageSelect.value : 'en';
            const inject_doc_id = activeDocSelect ? activeDocSelect.value : null;
            
            // Dispatch request
            fetch("/chatbot/send", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    message: message,
                    language: language,
                    inject_doc_id: inject_doc_id
                })
            })
            .then(res => res.json())
            .then(data => {
                // Remove Typing Indicator
                typingIndicator.remove();
                
                if (data.error) {
                    appendMessage(`Error: ${data.error}`, "bot", null, true);
                } else {
                    appendMessage(data.answer, "bot", data.id);
                }
            })
            .catch(err => {
                typingIndicator.remove();
                appendMessage(`Connection Error. Could not connect to claim assistant.`, "bot", null, true);
                console.error("Chat error:", err);
            });
        });
    }

    function appendMessage(text, role, chatId = null, isError = false) {
        const container = document.createElement("div");
        container.className = `chat-bubble-container ${role} animate-fade-in`;
        
        const bubble = document.createElement("div");
        bubble.className = "chat-bubble";
        if (isError) bubble.style.borderLeft = "4px solid #ef4444";
        
        // Basic Markdown-to-HTML conversion
        bubble.innerHTML = parseMarkdown(text);
        
        const avatar = document.createElement("img");
        avatar.className = "chat-avatar";
        if (role === "user") {
            avatar.src = "/static/images/user-avatar.png";
            avatar.onerror = () => { avatar.src = "https://cdn-icons-png.flaticon.com/512/3177/3177440.png"; };
        } else {
            avatar.src = "/static/images/bot-avatar.png";
            avatar.onerror = () => { avatar.src = "https://cdn-icons-png.flaticon.com/512/4712/4712038.png"; };
        }
        
        container.appendChild(avatar);
        container.appendChild(bubble);
        
        // Add speech & feedback actions to Bot bubbles
        if (role === "bot" && chatId) {
            const actionsDiv = document.createElement("div");
            actionsDiv.className = "d-flex gap-3 mt-2 border-top pt-2";
            actionsDiv.style.fontSize = "0.75rem";
            
            // Speak Button
            const speakBtn = document.createElement("a");
            speakBtn.href = "#";
            speakBtn.className = "text-muted text-decoration-none";
            speakBtn.innerHTML = '<i class="fas fa-volume-up"></i> Speak';
            speakBtn.addEventListener("click", (e) => {
                e.preventDefault();
                speakText(text);
            });
            actionsDiv.appendChild(speakBtn);
            
            // Feedback Trigger
            const feedbackTrigger = document.createElement("a");
            feedbackTrigger.href = "#";
            feedbackTrigger.className = "text-muted text-decoration-none";
            feedbackTrigger.innerHTML = '<i class="fas fa-thumbs-up"></i> Rate response';
            feedbackTrigger.addEventListener("click", (e) => {
                e.preventDefault();
                showFeedbackForm(bubble, chatId);
            });
            actionsDiv.appendChild(feedbackTrigger);
            
            bubble.appendChild(actionsDiv);
        }
        
        chatMessages.appendChild(container);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function appendTypingIndicator() {
        const container = document.createElement("div");
        container.className = "chat-bubble-container bot animate-fade-in";
        
        const avatar = document.createElement("img");
        avatar.className = "chat-avatar";
        avatar.src = "https://cdn-icons-png.flaticon.com/512/4712/4712038.png";
        
        const bubble = document.createElement("div");
        bubble.className = "chat-bubble";
        
        const indicator = document.createElement("div");
        indicator.className = "typing-indicator";
        indicator.innerHTML = '<div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div>';
        
        bubble.appendChild(indicator);
        container.appendChild(avatar);
        container.appendChild(bubble);
        chatMessages.appendChild(container);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
        return container;
    }

    // 3. Simple Markdown Parser
    function parseMarkdown(md) {
        if (!md) return "";
        let html = md
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;");
            
        // Headings
        html = html.replace(/^### (.*$)/gim, '<h5 class="mt-3 text-primary">$1</h5>');
        html = html.replace(/^## (.*$)/gim, '<h4 class="mt-3">$1</h4>');
        html = html.replace(/^# (.*$)/gim, '<h3 class="mt-3">$1</h3>');
        
        // Bold
        html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        
        // Lists
        html = html.replace(/^\s*\n\* (.*)/g, '\n<ul>\n<li>$1</li>\n</ul>');
        html = html.replace(/^\s*\n- (.*)/g, '\n<ul>\n<li>$1</li>\n</ul>');
        
        // Replace single newlines with breaks
        html = html.replace(/\n/g, '<br/>');
        return html;
    }

    // 4. Voice Input (Speech to Text)
    if (micBtn && chatInput) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (SpeechRecognition) {
            const recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;
            
            recognition.onstart = () => {
                micBtn.innerHTML = '<i class="fas fa-microphone text-danger animate-pulse"></i>';
                micBtn.style.backgroundColor = "rgba(239, 68, 68, 0.15)";
            };
            
            recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                chatInput.value = transcript;
            };
            
            recognition.onerror = (e) => {
                console.error("Speech Recognition Error:", e);
                resetMicUI();
            };
            
            recognition.onend = () => {
                resetMicUI();
            };
            
            micBtn.addEventListener("click", () => {
                recognition.start();
            });
        } else {
            micBtn.style.display = "none";
            console.log("Speech recognition not supported in this browser.");
        }
    }
    
    function resetMicUI() {
        if (!micBtn) return;
        micBtn.innerHTML = '<i class="fas fa-microphone"></i>';
        micBtn.style.backgroundColor = "transparent";
    }

    // 5. Speech Synthesis (Text to Speech)
    let currentUtterance = null;
    function speakText(text) {
        if ('speechSynthesis' in window) {
            // Cancel current reading if running
            window.speechSynthesis.cancel();
            
            // Clean text of markdown characters before speaking
            const cleanText = text.replace(/[*#`_\-]/g, "");
            
            const utterance = new SpeechSynthesisUtterance(cleanText);
            
            // Check language select for accents
            const lang = languageSelect ? languageSelect.value : 'en';
            if (lang === 'hi') {
                utterance.lang = 'hi-IN';
            } else if (lang === 'te') {
                utterance.lang = 'te-IN';
            } else {
                utterance.lang = 'en-US';
            }
            
            currentUtterance = utterance;
            window.speechSynthesis.speak(utterance);
        } else {
            alert("Text to speech is not supported in this browser.");
        }
    }

    // 6. Interactive Star Feedbacks
    function showFeedbackForm(bubbleElement, chatId) {
        // Prevent duplicate rating cards
        if (bubbleElement.querySelector(".feedback-form-container")) return;
        
        const formDiv = document.createElement("div");
        formDiv.className = "feedback-form-container border-top mt-2 pt-2 animate-fade-in";
        
        formDiv.innerHTML = `
            <div class="d-flex align-items-center justify-content-between mb-2">
                <strong>Help us improve?</strong>
                <div class="feedback-stars">
                    <i class="far fa-star star-btn" data-val="1"></i>
                    <i class="far fa-star star-btn" data-val="2"></i>
                    <i class="far fa-star star-btn" data-val="3"></i>
                    <i class="far fa-star star-btn" data-val="4"></i>
                    <i class="far fa-star star-btn" data-val="5"></i>
                </div>
            </div>
            <textarea class="form-control form-control-sm mb-2" placeholder="Optional comments..." rows="2"></textarea>
            <button class="btn btn-sm btn-primary w-100 send-feedback-btn" disabled>Submit Rating</button>
        `;
        
        bubbleElement.appendChild(formDiv);
        
        const stars = formDiv.querySelectorAll(".star-btn");
        const submitBtn = formDiv.querySelector(".send-feedback-btn");
        const commentArea = formDiv.querySelector("textarea");
        let selectedRating = 0;
        
        stars.forEach(star => {
            star.addEventListener("click", () => {
                selectedRating = parseInt(star.getAttribute("data-val"));
                submitBtn.removeAttribute("disabled");
                
                // Highlight star selections
                stars.forEach(s => {
                    const val = parseInt(s.getAttribute("data-val"));
                    if (val <= selectedRating) {
                        s.className = "fas fa-star star-btn active";
                    } else {
                        s.className = "far fa-star star-btn";
                    }
                });
            });
        });
        
        submitBtn.addEventListener("click", () => {
            fetch("/chatbot/feedback", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    chat_id: chatId,
                    rating: selectedRating,
                    comment: commentArea.value.trim()
                })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    formDiv.innerHTML = '<span class="text-success"><i class="fas fa-check-circle"></i> Thanks for your rating!</span>';
                    setTimeout(() => formDiv.remove(), 2500);
                } else {
                    alert("Error saving rating");
                }
            })
            .catch(err => {
                console.error("Feedback error:", err);
            });
        });
    }

    // 7. Audit Document Details Modal Getter
    window.viewDocAudit = function(docId) {
        fetch(`/upload/doc/${docId}`)
        .then(res => res.json())
        .then(doc => {
            if (doc.error) {
                Swal.fire("Error", doc.error, "error");
                return;
            }
            
            // Set modal values
            document.getElementById("modalDocTitle").innerText = doc.filename;
            document.getElementById("modalSummary").innerHTML = parseMarkdown(doc.analysis_summary || "No summary available.");
            document.getElementById("modalErrors").innerHTML = parseMarkdown(doc.missing_documents || "No specific missing files identified.");
            document.getElementById("modalSuggestions").innerHTML = parseMarkdown(doc.suggestions || "No recommendations generated.");
            
            // Open modal
            const auditModal = new bootstrap.Modal(document.getElementById('auditModal'));
            auditModal.show();
        })
        .catch(err => {
            console.error("Doc details fetch error:", err);
            Swal.fire("Error", "Could not fetch audit report. Please try again.", "error");
        });
    };

    // 8. Delete confirmations using SweetAlert2
    window.confirmDeleteDoc = function(docId) {
        Swal.fire({
            title: "Delete audited document?",
            text: "This action will remove the record from your database permanently.",
            icon: "warning",
            showCancelButton: true,
            confirmButtonColor: "#ef4444",
            cancelButtonColor: "#6b7280",
            confirmButtonText: "Yes, delete it"
        }).then((result) => {
            if (result.isConfirmed) {
                fetch(`/upload/delete/${docId}`, { method: "POST" })
                .then(res => res.json())
                .then(data => {
                    if (data.success) {
                        Swal.fire("Deleted!", "Document record removed.", "success")
                        .then(() => window.location.reload());
                    } else {
                        Swal.fire("Error", data.error, "error");
                    }
                });
            }
        });
    };

    window.confirmDeleteChat = function(chatId) {
        Swal.fire({
            title: "Delete chat message?",
            text: "This will remove the selected query from your conversational log.",
            icon: "warning",
            showCancelButton: true,
            confirmButtonColor: "#ef4444",
            confirmButtonText: "Yes, remove"
        }).then((result) => {
            if (result.isConfirmed) {
                fetch(`/chatbot/delete/${chatId}`, { method: "POST" })
                .then(res => res.json())
                .then(data => {
                    if (data.success) {
                        Swal.fire("Removed!", "Chat log deleted.", "success")
                        .then(() => window.location.reload());
                    } else {
                        Swal.fire("Error", data.error, "error");
                    }
                });
            }
        });
    };
});
