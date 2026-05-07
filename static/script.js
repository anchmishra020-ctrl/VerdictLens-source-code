document.addEventListener('DOMContentLoaded', () => {
    // Advanced Scroll Reveal
    const observerOptions = {
        root: null,
        rootMargin: '0px',
        threshold: 0.15
    };
    
    const observer = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                // Number Counter Animation
                const counter = entry.target.querySelector('.counter');
                if (counter && !counter.classList.contains('counted')) {
                    animateCounter(counter);
                    counter.classList.add('counted');
                }
            }
        });
    }, observerOptions);
    
    const animatedElements = document.querySelectorAll('.fade-up, .fade-left, .fade-right, .stat-box');
    animatedElements.forEach(el => observer.observe(el));

    // Dynamic Navbar
    const navbar = document.querySelector('.navbar');
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    });

    // Hamburger Menu
    const hamburger = document.querySelector('.hamburger');
    const mobileMenu = document.querySelector('.mobile-menu');
    
    if (hamburger) {
        hamburger.addEventListener('click', () => {
            hamburger.classList.toggle('active');
            mobileMenu.classList.toggle('active');
        });
    }

    // Mobile Menu Links Close
    document.querySelectorAll('.mobile-menu a').forEach(link => {
        link.addEventListener('click', () => {
            hamburger.classList.remove('active');
            mobileMenu.classList.remove('active');
        });
    });

    // 3D Tilt Effect on Bento Cards and Glass Panels
    const tiltElements = document.querySelectorAll('.bento-item:not(.no-tilt), .glass-panel:not(.upload-dashboard):not(.no-tilt), .criteria-card, .ui-mockup');
    
    tiltElements.forEach(el => {
        el.addEventListener('mousemove', (e) => {
            if(window.innerWidth < 768) return; // Disable tilt on mobile
            const rect = el.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            const centerX = rect.width / 2;
            const centerY = rect.height / 2;
            
            const tiltX = (y - centerY) / 20;
            const tiltY = (centerX - x) / 20;
            
            el.style.transform = `perspective(1000px) rotateX(${tiltX}deg) rotateY(${tiltY}deg) scale(1.02)`;
        });
        
        el.addEventListener('mouseleave', () => {
            el.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) scale(1)';
        });
    });

    // Custom Cursor
    const cursorDot = document.querySelector('.cursor-dot');
    const cursorOutline = document.querySelector('.cursor-outline');
    
    window.addEventListener('mousemove', (e) => {
        if(window.innerWidth < 768) return;
        const posX = e.clientX;
        const posY = e.clientY;
        
        cursorDot.style.left = `${posX}px`;
        cursorDot.style.top = `${posY}px`;
        
        cursorOutline.animate({
            left: `${posX}px`,
            top: `${posY}px`
        }, { duration: 500, fill: "forwards" });
    });

    // Hide custom cursor over PDF viewer to prevent stuck cursor bug
    document.querySelectorAll('.pdf-panel').forEach(panel => {
        panel.addEventListener('mouseenter', () => {
            if(cursorDot) cursorDot.style.opacity = '0';
            if(cursorOutline) cursorOutline.style.opacity = '0';
        });
        panel.addEventListener('mouseleave', () => {
            if(cursorDot) cursorDot.style.opacity = '1';
            if(cursorOutline) cursorOutline.style.opacity = '1';
        });
    });

    // Hover effect on links for cursor
    document.querySelectorAll('a, button, .bento-item').forEach(el => {
        el.addEventListener('mouseenter', () => {
            cursorOutline.style.transform = 'translate(-50%, -50%) scale(1.5)';
            cursorOutline.style.borderColor = 'var(--accent-gold)';
        });
        el.addEventListener('mouseleave', () => {
            cursorOutline.style.transform = 'translate(-50%, -50%) scale(1)';
            cursorOutline.style.borderColor = 'rgba(212, 175, 55, 0.5)';
        });
    });

    // Particles Canvas Background - Interactive Constellation
    const canvas = document.getElementById('particles');
    const ctx = canvas.getContext('2d');
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    
    let particlesArray = [];
    const numberOfParticles = window.innerWidth < 768 ? 50 : 120;
    
    let mouse = {
        x: null,
        y: null,
        radius: 150
    };

    window.addEventListener('mousemove', (e) => {
        mouse.x = e.x;
        mouse.y = e.y;
    });

    window.addEventListener('mouseout', () => {
        mouse.x = undefined;
        mouse.y = undefined;
    });
    
    class Particle {
        constructor() {
            this.x = Math.random() * canvas.width;
            this.y = Math.random() * canvas.height;
            this.size = Math.random() * 2 + 0.5;
            this.speedX = Math.random() * 1 - 0.5;
            this.speedY = Math.random() * 1 - 0.5;
            this.color = Math.random() > 0.5 ? 'rgba(212, 175, 55, 0.8)' : 'rgba(200, 16, 46, 0.6)';
        }
        update() {
            this.x += this.speedX;
            this.y += this.speedY;
            
            if(this.x < 0 || this.x > canvas.width) this.speedX = -this.speedX;
            if(this.y < 0 || this.y > canvas.height) this.speedY = -this.speedY;

            // Interactive mouse repulsion
            if (mouse.x != null && mouse.y != null && window.innerWidth >= 768) {
                let dx = mouse.x - this.x;
                let dy = mouse.y - this.y;
                let distance = Math.sqrt(dx * dx + dy * dy);
                if (distance < mouse.radius) {
                    const forceDirectionX = dx / distance;
                    const forceDirectionY = dy / distance;
                    const maxDistance = mouse.radius;
                    const force = (maxDistance - distance) / maxDistance;
                    const directionX = forceDirectionX * force * 5;
                    const directionY = forceDirectionY * force * 5;
                    this.x -= directionX;
                    this.y -= directionY;
                }
            }
        }
        draw() {
            ctx.fillStyle = this.color;
            ctx.beginPath();
            ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
            ctx.fill();
        }
    }
    
    function initParticles() {
        particlesArray = [];
        for (let i = 0; i < numberOfParticles; i++) {
            particlesArray.push(new Particle());
        }
    }
    initParticles();
    
    function connect() {
        let opacityValue = 1;
        for (let a = 0; a < particlesArray.length; a++) {
            for (let b = a; b < particlesArray.length; b++) {
                let distance = ((particlesArray[a].x - particlesArray[b].x) * (particlesArray[a].x - particlesArray[b].x))
                + ((particlesArray[a].y - particlesArray[b].y) * (particlesArray[a].y - particlesArray[b].y));
                if (distance < 15000) {
                    opacityValue = 1 - (distance / 15000);
                    ctx.strokeStyle = `rgba(212, 175, 55, ${opacityValue * 0.3})`;
                    ctx.lineWidth = 1;
                    ctx.beginPath();
                    ctx.moveTo(particlesArray[a].x, particlesArray[a].y);
                    ctx.lineTo(particlesArray[b].x, particlesArray[b].y);
                    ctx.stroke();
                }
            }
        }
    }
    
    function animateParticles() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        for (let i = 0; i < particlesArray.length; i++) {
            particlesArray[i].update();
            particlesArray[i].draw();
        }
        connect();
        requestAnimationFrame(animateParticles);
    }
    animateParticles();
    
    window.addEventListener('resize', () => {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
        initParticles();
    });

    // Number Counter Animation Function
    function animateCounter(el) {
        const target = +el.getAttribute('data-target');
        const duration = 2000;
        const stepTime = Math.abs(Math.floor(duration / target));
        let current = 0;
        const timer = setInterval(() => {
            current += Math.ceil(target / 100);
            if (current >= target) {
                el.innerText = target.toLocaleString();
                clearInterval(timer);
            } else {
                el.innerText = current.toLocaleString();
            }
        }, stepTime);
    }

    // PDF Upload Logic
    const dropzone = document.getElementById('dropzone');
    const pdfUpload = document.getElementById('pdf-upload');
    const browseBtn = document.getElementById('browse-btn');
    const dropzoneText = document.getElementById('dropzone-text');
    const langBtns = document.querySelectorAll('.lang-btn');
    let selectedLanguage = null;

    if (langBtns) {
        langBtns.forEach(btn => {
            btn.addEventListener('click', (e) => {
                langBtns.forEach(b => b.classList.remove('active'));
                e.target.classList.add('active');
                
                selectedLanguage = e.target.id === 'lang-english' ? 'English' : 'Kannada';
                
                // Unlock dropzone
                dropzone.classList.remove('disabled-zone');
                pdfUpload.disabled = false;
                browseBtn.disabled = false;
                dropzoneText.innerText = 'Drag & Drop Judgment PDF';
            });
        });
    }

    if (dropzone && pdfUpload && browseBtn) {
        browseBtn.addEventListener('click', (e) => {
            e.preventDefault();
            pdfUpload.click();
        });

        dropzone.addEventListener('click', (e) => {
            if (e.target !== browseBtn && e.target !== pdfUpload) {
                pdfUpload.click();
            }
        });

        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            dropzone.addEventListener(eventName, preventDefaults, false);
        });

        function preventDefaults(e) {
            e.preventDefault();
            e.stopPropagation();
        }

        ['dragenter', 'dragover'].forEach(eventName => {
            dropzone.addEventListener(eventName, () => {
                dropzone.style.borderColor = 'var(--accent-gold)';
                dropzone.style.background = 'rgba(212, 175, 55, 0.05)';
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropzone.addEventListener(eventName, () => {
                dropzone.style.borderColor = '';
                dropzone.style.background = '';
            }, false);
        });

        dropzone.addEventListener('drop', (e) => {
            const dt = e.dataTransfer;
            const files = dt.files;
            handleFiles(files);
        });

        pdfUpload.addEventListener('change', function() {
            handleFiles(this.files);
        });

        function handleFiles(files) {
            if (files.length === 0) return;
            const file = files[0];
            
            if (file.type !== 'application/pdf') {
                alert('Please upload a PDF file.');
                return;
            }

            uploadFile(file);
        }

        function uploadFile(file) {
            if (!selectedLanguage) {
                alert('Please select a language first.');
                return;
            }

            const formData = new FormData();
            formData.append('file', file);
            formData.append('language', selectedLanguage);
            
            dropzoneText.innerText = `Uploading ${file.name}...`;
            dropzone.style.opacity = '0.7';
            browseBtn.disabled = true;

            fetch('/upload', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                dropzone.style.opacity = '1';
                browseBtn.disabled = false;
                
                if (data.success) {
                    dropzoneText.innerHTML = `<span class="text-gold">Success!</span> Uploaded. Starting extraction...`;
                    
                    // Show progress UI
                    const progressContainer = document.getElementById('upload-progress-container');
                    const statusText = document.getElementById('progress-status-text');
                    const percentageText = document.getElementById('progress-percentage');
                    const barFill = document.getElementById('progress-bar-fill');
                    
                    if (progressContainer) {
                        progressContainer.style.display = 'block';
                        statusText.innerText = 'Initializing extraction...';
                        percentageText.innerText = '0%';
                        barFill.style.width = '0%';
                        
                        // Start polling
                        const filename = data.filename;
                        const pollInterval = setInterval(() => {
                            fetch(`/progress/${filename}`)
                            .then(res => res.json())
                            .then(statusData => {
                                if (statusData.status === "starting") {
                                    statusText.innerText = 'Converting PDF to images...';
                                } else if (statusData.status === "processing") {
                                    const total = statusData.total_pages || 1;
                                    const current = statusData.current_page || 0;
                                    const pct = Math.floor((current / total) * 90); // reserve last 10% for LLM
                                    
                                    statusText.innerText = `[Page ${current}/${total}] Processing page-${current}...`;
                                    percentageText.innerText = `${pct}%`;
                                    barFill.style.width = `${pct}%`;
                                } else if (statusData.status === "completed") {
                                    clearInterval(pollInterval);
                                    statusText.innerText = 'Extraction fully completed! Refreshing data...';
                                    percentageText.innerText = '100%';
                                    barFill.style.width = '100%';
                                    
                                    setTimeout(() => {
                                        window.location.reload();
                                    }, 2000);
                                }
                            })
                            .catch(err => console.error("Polling error:", err));
                        }, 1000);
                    }
                } else {
                    alert(data.error || 'Upload failed.');
                    dropzoneText.innerText = 'Drag & Drop Judgment PDF';
                }
            })
            .catch(error => {
                console.error('Error:', error);
                dropzone.style.opacity = '1';
                browseBtn.disabled = false;
                dropzoneText.innerText = 'Drag & Drop Judgment PDF';
                alert('An error occurred during upload. Is the backend server running?');
            });
        }
    }

    // --- TASK: Real Data UI Integration ---

    // Utility: Parse Deadline Logic
    function parseDeadline(raw, baseDateStr) {
        let baseDate = new Date();
        if (baseDateStr && baseDateStr !== ":null") {
            baseDate = new Date(baseDateStr);
        }

        let addedDays = 0;
        raw = (raw || "").toLowerCase();
        
        const numberMap = { "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "ten": 10, "fifteen": 15, "twenty": 20, "thirty": 30, "sixty": 60, "ninety": 90 };
        
        let match = raw.match(/(\d+)/);
        if (match) {
            addedDays = parseInt(match[1]);
        } else {
            for (const [word, num] of Object.entries(numberMap)) {
                if (raw.includes(word)) {
                    addedDays = num;
                    break;
                }
            }
        }
        
        if (raw.includes("week")) addedDays *= 7;
        if (raw.includes("month")) addedDays *= 30;

        if (addedDays > 0) {
            const deadlineDate = new Date(baseDate);
            deadlineDate.setDate(deadlineDate.getDate() + addedDays);
            const dd = String(deadlineDate.getDate()).padStart(2, '0');
            const mm = String(deadlineDate.getMonth() + 1).padStart(2, '0');
            const yyyy = deadlineDate.getFullYear();
            return { days: addedDays, text: `${dd}/${mm}/${yyyy}` };
        } else if (raw.includes("immediate") || raw.includes("24 hour")) {
            return { days: 0, text: "IMMEDIATE" };
        }
        return { days: 9999, text: "Not Specified" };
    }

    // Process complete PDF data to compute overall case summary
    function computeOverallSummary(dbRecord) {
        const data = dbRecord.extraction_data || {};
        const case_id = data.case_metadata?.case_id || "Unknown";
        const judgment_date = data.case_metadata?.judgment_date;

        let allDepts = new Set();
        let isHighRisk = false;
        let shortestDeadlineDays = 9999;
        let overallDeadlineText = "Not Specified";

        // Filter valid actions
        const uniqueActions = [];
        const seenQuotes = new Set();
        (data.department_actions || []).forEach(action => {
            const quote = action.verification?.exact_highlight_quote;
            if (quote && !seenQuotes.has(quote)) {
                seenQuotes.add(quote);
                uniqueActions.push(action);
            }
        });

        uniqueActions.forEach(action => {
            if (action.department_name) allDepts.add(action.department_name);
            
            const rec = action.decision_intelligence?.recommendation || "";
            if (rec.toLowerCase().includes("appeal")) isHighRisk = true;
            
            const deadlineRes = parseDeadline(action.deadline_raw, judgment_date);
            if (deadlineRes.days < shortestDeadlineDays) {
                shortestDeadlineDays = deadlineRes.days;
                overallDeadlineText = deadlineRes.text;
            }
        });

        const riskLevel = isHighRisk ? "High Risk" : "Low Risk";
        const riskBadge = isHighRisk ? "badge-high" : "badge-low";
        
        let deptString = Array.from(allDepts).join(", ");
        if (deptString.length > 30) deptString = deptString.substring(0, 30) + "...";
        if (!deptString) deptString = "Unknown";

        return {
            filename: dbRecord.filename,
            case_id: case_id,
            departments: deptString,
            deadline: overallDeadlineText,
            risk_level: riskLevel,
            risk_badge: riskBadge,
            all_actions: uniqueActions,
            judgment_date: judgment_date
        };
    }

    function fetchAndRenderDashboard() {
        fetch('/api/recent-extractions')
            .then(res => res.json())
            .then(data => {
                const tbody = document.getElementById("extractions-body");
                if (!tbody) return;
                tbody.innerHTML = "";
                
                if (!data.extractions || data.extractions.length === 0) {
                    tbody.innerHTML = `<tr><td colspan="5" class="text-center text-muted" style="padding: 20px;">No extractions found in database. Upload a PDF to begin.</td></tr>`;
                    return;
                }

                const processedCases = data.extractions.map(computeOverallSummary);

                processedCases.forEach((item, index) => {
                    const tr = document.createElement("tr");
                    tr.innerHTML = `
                        <td><strong>${item.case_id}</strong></td>
                        <td>${item.departments}</td>
                        <td class="font-mono text-gold">${item.deadline}</td>
                        <td><span class="badge-status ${item.risk_badge}">${item.risk_level}</span></td>
                        <td><button class="btn btn-outline view-details-btn" data-index="${index}" style="padding: 6px 12px; font-size: 0.8rem;">View Details</button></td>
                    `;
                    tbody.appendChild(tr);
                });

                document.querySelectorAll(".view-details-btn").forEach(btn => {
                    btn.addEventListener("click", (e) => {
                        const idx = e.target.getAttribute("data-index");
                        openSplitScreen(processedCases[idx]);
                    });
                });
            })
            .catch(err => console.error("Error fetching extractions:", err));
    }

    function openSplitScreen(caseItem) {
        document.getElementById("dashboard").style.display = "none";
        const splitView = document.getElementById("verification-split-view");
        splitView.style.display = "block";
        window.scrollTo({ top: splitView.offsetTop - 100, behavior: "smooth" });

        document.getElementById("split-case-id").innerText = caseItem.case_id;

        const container = document.getElementById("split-actions-container");
        container.innerHTML = "";

        if (caseItem.all_actions.length === 0) {
            container.innerHTML = `<p class="text-muted">No actionable directives found for this case.</p>`;
        } else {
            caseItem.all_actions.forEach((action, idx) => {
                const rec = action.decision_intelligence?.recommendation || "Unknown";
                const isHighRisk = rec.toLowerCase().includes("appeal");
                
                const deadlineRes = parseDeadline(action.deadline_raw, caseItem.judgment_date);
                
                const card = document.createElement("div");
                card.className = "bento-item mb-4 no-tilt";
                card.style = "transform: none !important; margin-bottom: 20px; padding: 20px; background: rgba(255,255,255,0.02); border: 1px solid var(--border-glass); border-radius: 8px;";
                
                card.innerHTML = `
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div class="layer-badge" style="background: rgba(212,175,55,0.1); color: var(--accent-gold);">${action.department_name || "Unknown Dept"}</div>
                        <span class="badge-status ${isHighRisk ? 'badge-high' : 'badge-low'}" style="font-size: 0.7rem;">${isHighRisk ? 'Appeal Advised' : 'Compliance Setup'}</span>
                    </div>
                    <p class="mt-2 text-white" style="font-size: 0.95rem; border-left: 2px solid var(--accent-gold); padding-left: 15px; margin-top: 15px; line-height: 1.5;">
                        ${action.action_summary || "No summary"}
                    </p>
                    <div class="mt-3" style="display: flex; gap: 20px;">
                        <div class="data-point" style="margin-bottom: 0;">
                            <label style="font-size: 0.7rem; color: var(--text-secondary);">Calculated Deadline</label>
                            <div class="value text-gold" style="font-size: 0.9rem;">${deadlineRes.text}</div>
                        </div>
                    </div>
                    <button class="btn btn-outline verify-action-btn mt-4" data-page="${action.verification?.page_number || 1}" data-filename="${caseItem.filename}" style="width: 100%; border-color: rgba(255,255,255,0.1); padding: 8px; font-size: 0.85rem; color: var(--text-secondary);">
                        🔍 Verify Source Page (Pg. ${action.verification?.page_number || 1})
                    </button>
                `;
                container.appendChild(card);
            });

            // Wire up the new dynamic verify buttons
            document.querySelectorAll(".verify-action-btn").forEach(btn => {
                btn.addEventListener("click", (e) => {
                    const pageNum = e.target.getAttribute("data-page");
                    const filename = e.target.getAttribute("data-filename");
                    const imageContainer = document.getElementById("image-viewer-container");
                    
                    // Highlight selected button
                    document.querySelectorAll(".verify-action-btn").forEach(b => {
                        b.style.borderColor = "rgba(255,255,255,0.1)";
                        b.style.color = "var(--text-secondary)";
                    });
                    e.target.style.borderColor = "var(--accent-gold)";
                    e.target.style.color = "var(--accent-gold)";

                    // Fetch real image from the output static folder
                    const imageUrl = `/output/${encodeURIComponent(filename)}/pages/page_${pageNum}.png`;
                    
                    imageContainer.innerHTML = `<img src="${imageUrl}" alt="Page Evidence" style="max-width: 100%; max-height: 100%; object-fit: contain; border-radius: 8px; box-shadow: 0 0 20px rgba(0,0,0,0.5);" onerror="this.src='https://via.placeholder.com/600x800.png?text=Evidence+Image+Not+Found'" />`;
                });
            });
        }

        // Reset image viewer
        document.getElementById("image-viewer-container").innerHTML = `<p class="text-muted" style="text-align: center; margin-top: 50%;">Click 'Verify Source Page' on any directive to load document evidence.</p>`;
    }

    const backBtn = document.getElementById("back-to-dashboard");
    if (backBtn) {
        backBtn.addEventListener("click", (e) => {
            e.preventDefault();
            document.getElementById("verification-split-view").style.display = "none";
            document.getElementById("dashboard").style.display = "block";
            window.scrollTo({ top: document.getElementById("dashboard").offsetTop - 100, behavior: "smooth" });
        });
    }

    // Initialize Dashboard
    fetchAndRenderDashboard();
});
