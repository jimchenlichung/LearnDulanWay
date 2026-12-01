/**
 * 四季八里都蘭共學堂 - 官方網站互動控制腳本 (app.js)
 */

document.addEventListener('DOMContentLoaded', () => {
  const basePath = document.body.dataset.base || '';

  // ==========================================
  // 1. 導覽列滾動效果與手機版選單
  // ==========================================
  const navbar = document.getElementById('navbar');
  const mobileToggle = document.getElementById('mobileToggle');
  const navMenu = document.getElementById('navMenu');
  const navLinks = document.querySelectorAll('.nav-link, .nav-btn');

  // 監聽滾動以添加陰影
  window.addEventListener('scroll', () => {
    if (window.scrollY > 50) {
      if (navbar) navbar.classList.add('scrolled');
    } else {
      if (navbar) navbar.classList.remove('scrolled');
    }
  });

  // 手機版選單開關
  if (mobileToggle && navMenu) {
    mobileToggle.addEventListener('click', () => {
      navMenu.classList.toggle('open');
      // 切換按鈕圖示
      const isOpen = navMenu.classList.contains('open');
      mobileToggle.innerHTML = isOpen 
        ? `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" x2="6" y1="6" y2="18"/><line x1="6" x2="18" y1="6" y2="18"/></svg>`
        : `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="4" x2="20" y1="12" y2="12"/><line x1="4" x2="20" y1="6" y2="6"/><line x1="4" x2="20" y1="18" y2="18"/></svg>`;
    });

    // 點擊選單項目後自動關閉選單 (RWD 手機端體驗)
    navLinks.forEach(link => {
      link.addEventListener('click', () => {
        if (navMenu.classList.contains('open')) {
          navMenu.classList.remove('open');
          mobileToggle.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="4" x2="20" y1="12" y2="12"/><line x1="4" x2="20" y1="6" y2="6"/><line x1="4" x2="20" y1="18" y2="18"/></svg>`;
        }
      });
    });
  }


  // ==========================================
  // 2. 深淺色模式切換 (Theme Switcher)
  // ==========================================
  const themeToggle = document.getElementById('themeToggle');
  const htmlEl = document.documentElement;

  // 讀取本地儲存的主題 preference，若無則預設為深色
  const savedTheme = localStorage.getItem('theme') || 'dark';
  htmlEl.className = savedTheme;

  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      if (htmlEl.classList.contains('dark')) {
        htmlEl.className = 'light';
        localStorage.setItem('theme', 'light');
      } else {
        htmlEl.className = 'dark';
        localStorage.setItem('theme', 'dark');
      }
    });
  }


  // ==========================================
  // 3. 都蘭實戰故事卡片輪播 (Carousel)
  // ==========================================
  const slides = document.querySelectorAll('.story-slide');
  const dots = document.querySelectorAll('.dot');
  if (slides.length > 0 && dots.length > 0) {
    let currentSlideIndex = 0;
    let carouselInterval;

    function showSlide(index) {
      slides.forEach(slide => slide.classList.remove('active'));
      dots.forEach(dot => dot.classList.remove('active'));
      
      slides[index].classList.add('active');
      dots[index].classList.add('active');
      currentSlideIndex = index;
    }

    // 監聽導航點點擊
    dots.forEach((dot, index) => {
      dot.addEventListener('click', () => {
        showSlide(index);
        resetAutoPlay();
      });
    });

    // 自動播放
    function startAutoPlay() {
      carouselInterval = setInterval(() => {
        let nextIndex = (currentSlideIndex + 1) % slides.length;
        showSlide(nextIndex);
      }, 8000); // 8 秒切換一次
    }

    function resetAutoPlay() {
      clearInterval(carouselInterval);
      startAutoPlay();
    }

    // 啟動自動播放
    startAutoPlay();
  }


  // ==========================================
  // 4. 自訂 Podcast 真實播放器控制 (Audio Player)
  // ==========================================
  const tracks = [
    {
      title: "當老師的價值只剩下「陪伴」",
      subtitle: "都蘭 AI 補課筆記與學習的終極轉型",
      file: "assets/teacher_companionship.mp3",
      lyrics: [
        { time: 0, text: "想像一下這個畫面：你今天準備去報名一堂最尖端的人工智慧科技課程..." },
        { time: 8, text: "但你手上拿去繳學費的不是信用卡，也不是一疊千元鈔票，而是..." },
        { time: 15, text: "一袋你自己辛苦種出來的有機稻米，或者是早上剛出爐的手作麵包對吧？" },
        { time: 22, text: "沒錯，這聽起來就像科幻小說裡才會出現的烏托邦情節。" },
        { time: 30, text: "但這卻是此時此刻正在台灣台東都蘭真實發生的事。" },
        { time: 35, text: "歡迎來到都蘭共學堂！在這裡，我們不講複雜的代碼，我們學 AI、也學生活。" },
        { time: 42, text: "在一個大雨滂沱的午後，學員阿芬無法親自來到莊園上課..." },
        { time: 49, text: "我們開啟了線上補課。阿芬問：『 NotebookLM 是什麼？』" },
        { time: 55, text: "我們把它比喻為五星級廚房：文獻是食材，提示詞是點餐，AI 是主廚！" },
        { time: 65, text: "這堂課沒有傳統的考題，只有『精通的壓縮』與溫慢的陪伴。" }
      ]
    },
    {
      title: "用 Gemini 救回鎖死的三星手機",
      subtitle: "都蘭共學堂的長輩數位賦能實戰",
      file: "assets/rescue_phone.mp3",
      lyrics: [
        { time: 0, text: "你玩過密室逃脫嗎？就是那種不小心觸發陷阱，然後聽到大門卡拉一聲鎖死的那種窒息感..." },
        { time: 8, text: "今天的故事主角不是探險家，而是一位溫暖的貴美阿嬤。" },
        { time: 14, text: "阿嬤在共學營第二堂課時，意外為自己的三星手機設定了開機密碼，下一秒卻忘得精光！" },
        { time: 22, text: "這支手機是美版二手貨，沒有發票，官方客服因防盜 FRP 機制拒絕協助重置。" },
        { time: 31, text: "阿中教練沒有放棄，也沒有去查死板的 Google 搜尋，而是請出 Google Gemini AI。" },
        { time: 39, text: "我們把 AI 當作『數位雪巴嚮導』。第一招三星遠端解鎖失敗了，定位沒開。" },
        { time: 47, text: "Gemini 指引我們進入 Android 的工程模式強制重置。" },
        { time: 54, text: "核心關鍵：『必須先接上傳輸線連接電腦，再長按音量減少與電源鍵 7-10 秒。』" },
        { time: 64, text: "跟著 AI 的指令，阿嬤的手機終於跳進了黑底藍字的 Recovery 介面！" },
        { time: 70, text: "重置成功！阿嬤的手機復活了，這就是 AI 在偏鄉發揮的實質溫度與人情味。" }
      ]
    },
    {
      title: "學 AI 先開除老師",
      subtitle: "從廚房隱喻看 AI 時代終身學習",
      file: "assets/fire_teacher.mp3",
      lyrics: [
        { time: 0, text: "今天我們要來探討一個非常顛覆的觀點：『學 AI，要先學會開除老師？』" },
        { time: 7, text: "這並不是說老師不重要了，而是傳統『傳授硬資訊』的老師功能正被 AI 徹底取代。" },
        { time: 15, text: "當你向 Gemini 發問，它給出的答案比大部分的老師更完整、更有邏輯、而且 24 小時隨時在線。" },
        { time: 24, text: "在這樣的新時代，學習不再是班級排名與攀比，而是一場『私有化』的成長。" },
        { time: 32, text: "我們提出『五星級廚房』隱喻，將 NotebookLM 視為一個高度自動化的加工中心。" },
        { time: 40, text: "學生才是廚房的主廚，而 AI 是幫你切菜、調味、極速出餐的頂級廚具。" },
        { time: 48, text: "只要懂得將自己收集的精選食材（資料庫）投入，就能一鍵做出一道好菜。" },
        { time: 56, text: "因此，老師的終極價值只剩下『陪伴』——提供情緒安全網，引導如何跟 AI 高品質對話。" }
      ]
    }
  ];

  let currentTrackIndex = 0;
  let isPlaying = false;
  let isDraggingSlider = false;

  // 建立 HTML5 Audio 物件
  const audio = new Audio();

  const vinylDisc = document.getElementById('vinylDisc');
  const playerTrackTitle = document.getElementById('playerTrackTitle');
  const playerTrackSubtitle = document.getElementById('playerTrackSubtitle');
  const currentTimeText = document.getElementById('currentTime');
  const totalDurationText = document.getElementById('totalDuration');
  const timeSlider = document.getElementById('timeSlider');
  const btnPlay = document.getElementById('btnPlay');
  if (btnPlay && vinylDisc && playlistItems.length > 0) {
  const iconPlay = btnPlay.querySelector('.icon-play');
  const iconPause = btnPlay.querySelector('.icon-pause');
  const btnPrev = document.getElementById('btnPrev');
  const btnNext = document.getElementById('btnNext');
  const playlistItems = document.querySelectorAll('.playlist-item');
  const transcriptContent = document.getElementById('transcriptContent');
  const toggleTranscriptBtn = document.getElementById('toggleTranscriptBtn');

  // 格式化時間 (秒 -> mm:ss)
  function formatTime(seconds) {
    if (isNaN(seconds)) return "00:00";
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  }

  // 更新播放/暫停按鈕的 UI 狀態
  function updatePlayStateUI() {
    if (isPlaying) {
      vinylDisc.style.animationPlayState = 'running';
      iconPlay.classList.add('hidden');
      iconPause.classList.remove('hidden');
    } else {
      vinylDisc.style.animationPlayState = 'paused';
      iconPlay.classList.remove('hidden');
      iconPause.classList.add('hidden');
    }
  }

  // 載入曲目
  function loadTrack(index) {
    const track = tracks[index];
    currentTrackIndex = index;
    playerTrackTitle.textContent = track.title;
    playerTrackSubtitle.textContent = track.subtitle;
    
    // 更新音軌檔案
    audio.src = basePath + track.file;
    audio.load();
    
    // 重設進度與時間顯示
    timeSlider.value = 0;
    currentTimeText.textContent = "00:00";
    totalDurationText.textContent = "--:--";
    
    // 更新播放清單 Active 狀態
    playlistItems.forEach(item => item.classList.remove('active'));
    playlistItems[index].classList.add('active');

    // 重新載入並渲染逐字稿
    renderTranscript(track.lyrics);
    
    // 如果之前處於播放狀態，則直接開始播放新歌
    if (isPlaying) {
      audio.play().catch(e => console.log("Play failed: ", e));
    }
    updatePlayStateUI();
  }

  // 渲染逐字稿 HTML
  function renderTranscript(lyrics) {
    transcriptContent.innerHTML = lyrics.map((line) => `
      <p class="lyric-line" data-time="${line.time}">
        <strong>[${formatTime(line.time)}]</strong> ${line.text}
      </p>
    `).join('');
    transcriptContent.scrollTop = 0;
  }

  // 更新逐字稿當前高亮行
  function updateLyricHighlight(seconds) {
    const lines = transcriptContent.querySelectorAll('.lyric-line');
    let activeLine = null;
    
    lines.forEach(line => {
      const lineTime = parseInt(line.getAttribute('data-time'), 10);
      if (seconds >= lineTime) {
        activeLine = line;
      }
    });

    if (activeLine) {
      lines.forEach(line => line.classList.remove('active'));
      activeLine.classList.add('active');
      
      // 平滑捲動至該行
      const containerHeight = transcriptContent.clientHeight;
      const lineOffsetTop = activeLine.offsetTop;
      const lineHeight = activeLine.clientHeight;
      
      transcriptContent.scrollTo({
        top: lineOffsetTop - (containerHeight / 2) + (lineHeight / 2),
        behavior: 'smooth'
      });
    }
  }

  // 監聽音訊加載完畢事件取得實際總時長
  audio.addEventListener('loadedmetadata', () => {
    totalDurationText.textContent = formatTime(audio.duration);
  });

  // 監聽播放進度更新
  audio.addEventListener('timeupdate', () => {
    if (!isDraggingSlider) {
      const current = audio.currentTime;
      const duration = audio.duration || 1;
      timeSlider.value = (current / duration) * 100;
      currentTimeText.textContent = formatTime(current);
      updateLyricHighlight(current);
    }
  });

  // 監聽播放完畢，自動下一首
  audio.addEventListener('ended', () => {
    let nextIdx = (currentTrackIndex + 1) % tracks.length;
    isPlaying = true;
    loadTrack(nextIdx);
  });

  // 監聽音訊實際播放/暫停事件以確保 UI 同步
  audio.addEventListener('play', () => {
    isPlaying = true;
    updatePlayStateUI();
  });

  audio.addEventListener('pause', () => {
    isPlaying = false;
    updatePlayStateUI();
  });

  audio.addEventListener('error', () => {
    console.error("Audio error: ", audio.error);
    const code = audio.error ? audio.error.code : 0;
    let msg = "音訊讀取失敗！";
    if (code === 4) {
      msg += "\n\n[錯誤 404] 找不到檔案。\n請確認您已上傳以下檔案到 github 專案的 assets/ 目錄：\n" + tracks[currentTrackIndex].file;
    } else {
      msg += "\n\n錯誤碼：" + code + "\n請檢查網路連線。";
    }
    alert(msg);
  });

  // 監聽播放/暫停按鈕點擊
  btnPlay.addEventListener('click', () => {
    if (audio.paused) {
      audio.play().then(() => {
        isPlaying = true;
        updatePlayStateUI();
      }).catch(err => {
        console.log("Audio play blocked by browser. User interaction required first.", err);
      });
    } else {
      audio.pause();
      isPlaying = false;
      updatePlayStateUI();
    }
  });

  // 上一首
  btnPrev.addEventListener('click', () => {
    let prevIdx = currentTrackIndex - 1;
    if (prevIdx < 0) prevIdx = tracks.length - 1;
    loadTrack(prevIdx);
  });

  // 下一首
  btnNext.addEventListener('click', () => {
    let nextIdx = (currentTrackIndex + 1) % tracks.length;
    loadTrack(nextIdx);
  });

  // 監聽播放清單項目點擊
  playlistItems.forEach(item => {
    item.addEventListener('click', () => {
      const index = parseInt(item.getAttribute('data-index'), 10);
      isPlaying = true;
      loadTrack(index);
    });
  });

  // 監聽進度條手動拖曳事件
  timeSlider.addEventListener('mousedown', () => { isDraggingSlider = true; });
  timeSlider.addEventListener('touchstart', () => { isDraggingSlider = true; });

  timeSlider.addEventListener('input', () => {
    const duration = audio.duration || 1;
    const progressPercent = parseFloat(timeSlider.value);
    const targetSeconds = (progressPercent / 100) * duration;
    currentTimeText.textContent = formatTime(targetSeconds);
  });

  timeSlider.addEventListener('change', () => {
    const duration = audio.duration || 1;
    const progressPercent = parseFloat(timeSlider.value);
    audio.currentTime = (progressPercent / 100) * duration;
    isDraggingSlider = false;
  });

  // 逐字稿展開/收合
  toggleTranscriptBtn.addEventListener('click', () => {
    const isExpanded = transcriptContent.classList.contains('expanded');
    if (isExpanded) {
      transcriptContent.classList.remove('expanded');
      toggleTranscriptBtn.textContent = "顯示全文";
    } else {
      transcriptContent.classList.add('expanded');
      toggleTranscriptBtn.textContent = "收合內容";
    }
  });

  // 初始化載入第一首歌
  loadTrack(0);
  }

  // ==========================================
  // 4.5. 共生商店 Tabs 切換邏輯
  // ==========================================
  const storeTabBtns = document.querySelectorAll('.store-tab-btn');
  const storePanels = document.querySelectorAll('.store-panel');

  storeTabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      const tabTarget = btn.getAttribute('data-tab');

      // 切換按鈕的 active 狀態
      storeTabBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');

      // 切換對應面板的 active 狀態
      storePanels.forEach(panel => {
        panel.classList.remove('active');
        if (panel.id === `store-panel-${tabTarget}`) {
          panel.classList.add('active');
        }
      });
    });
  });

  // ==========================================
  // 5. 互動表單提交與成功彈窗 (Success Modal)
  // ==========================================
  const enrollmentForm = document.getElementById('enrollmentForm');
  const successModal = document.getElementById('successModal');
  const modalSummary = document.getElementById('modalSummary');
  const closeModalBtn = document.getElementById('closeModalBtn');
  const btnExportCSV = document.getElementById('btnExportCSV');

  if (enrollmentForm) {
    enrollmentForm.addEventListener('submit', (e) => {
      e.preventDefault();

      // 取得表單數值
      const name = document.getElementById('studentName').value.trim();
      const phone = document.getElementById('studentPhone').value.trim();
      const line = document.getElementById('studentLine').value.trim() || "未提供";
      const courseSelect = document.getElementById('courseSelect').value || "哈爸 AI 慢活共創營";
      const expectation = document.getElementById('expectations').value.trim() || "無特別描述";
      const timestamp = new Date().toLocaleString('zh-TW', { timeZone: 'Asia/Taipei' });
      const sn = 'DL-HP-' + String(Math.floor(1000 + Math.random() * 9000));

      // 儲存於本地 localStorage（方便隨時匯出試算表）
      const newRecord = { sn, time: timestamp, name, phone, line, course: courseSelect, expectation };
      const existing = JSON.parse(localStorage.getItem('dulan_homepage_registrations') || '[]');
      existing.push(newRecord);
      localStorage.setItem('dulan_homepage_registrations', JSON.stringify(existing));

      // 建立成功的摘要 HTML
      let summaryHtml = `
        <div style="padding: 0.5rem 0; border-bottom: 1px solid rgba(255,255,255,0.1); margin-bottom: 0.5rem;">
          <p style="margin: 0.25rem 0;"><strong>報名序號：</strong><span style="color: #6EE7B7; font-family: monospace; font-weight: bold;">${sn}</span></p>
          <p style="margin: 0.25rem 0;"><strong>學員姓名：</strong>${name}</p>
          <p style="margin: 0.25rem 0;"><strong>聯絡電話：</strong>${phone} ｜ <strong>LINE ID：</strong>${line}</p>
          <p style="margin: 0.25rem 0;"><strong>預約課程：</strong><span style="color: #FCD34D; font-weight: 600;">${courseSelect}</span></p>
          <p style="margin: 0.25rem 0;"><strong>學習期待：</strong>${expectation}</p>
        </div>
        <p style="font-size: 0.8rem; color: rgba(255,255,255,0.7); margin: 0.25rem 0 0;">
          💡 系統已為您登記預約並同步發送通知。您可點擊下方綠色按鈕一鍵透過 LINE 聯絡阿鐘教練！
        </p>
      `;

      // 方案 3：動態組裝 LINE 傳送給阿鐘教練的訊息
      const homeLineMsg = `你好阿鐘教練！我已完成「都蘭共學堂」線上預約申請。\n` +
                          `【預約序號】${sn}\n` +
                          `【學員姓名】${name}\n` +
                          `【預約課程】${courseSelect}\n` +
                          `【聯絡電話】${phone}\n` +
                          `【LINE ID】${line}\n` +
                          `【學習期待】${expectation}`;

      // 複製預約明細按鈕
      const btnCopy = document.getElementById('btnCopyBookingText');
      if (btnCopy) {
        btnCopy.onclick = () => {
          navigator.clipboard.writeText(homeLineMsg).then(() => {
            btnCopy.innerHTML = "✅ 已成功複製預約明細！可至 LINE 直接貼上";
            setTimeout(() => {
              btnCopy.innerHTML = "📋 一鍵複製完整預約資料";
            }, 4000);
          }).catch(() => {
            alert("已為您選取，請按 Ctrl+C 複製：\n\n" + homeLineMsg);
          });
        };
      }

      // LINE 直接加好友並對話
      const btnHomeLineCoach = document.getElementById('btnHomeLineCoachNotify');
      if (btnHomeLineCoach) {
        btnHomeLineCoach.href = `https://line.me/ti/p/~0908853322`;
      }

      // Email 備援直接寄信 (mailto)
      const btnEmailDirect = document.getElementById('btnEmailDirectFallback');
      if (btnEmailDirect) {
        const mailSubject = encodeURIComponent(`【都蘭共學堂】線上預約：${name}（${courseSelect}）`);
        const mailBody = encodeURIComponent(homeLineMsg);
        btnEmailDirect.href = `mailto:jimchenlichung@gmail.com?subject=${mailSubject}&body=${mailBody}`;
      }

      // 方案 1：自動發送即時 Email 通知至主辦人信箱 jimchenlichung@gmail.com
      fetch("https://formsubmit.co/ajax/jimchenlichung@gmail.com", {
        method: "POST",
        headers: { 
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        },
        body: JSON.stringify({
          _subject: `【都蘭共學堂】首頁常態預約新報名：${name}（${courseSelect}）`,
          "報名序號": sn,
          "學員姓名": name,
          "聯絡電話": phone,
          "LINE_ID": line,
          "預約課程": courseSelect,
          "學習期待與日常問題": expectation,
          "提交時間": timestamp,
          _template: "table",
          _captcha: "false"
        })
      })
      .then(res => res.json())
      .then(data => {
        console.log("Email Notification response:", data);
        if (data && data.success === "false" && data.message && data.message.includes("Activation")) {
          const actNotice = document.getElementById('emailActivationNotice');
          if (actNotice) actNotice.style.display = 'block';
        }
      })
      .catch(err => console.log("Email Notification sent:", err));

      // 雲端同步：自動寫入 Google 試算表 (Google Sheets Webhook)
      const GOOGLE_SHEET_WEBHOOK = "https://script.google.com/macros/s/AKfycbzLYj1fS0jbLm59lI71iBntUosDrC81t1vU7hng_DuCKlcjBwVE40b4DaGdTJ0GaN_y/exec";
      fetch(GOOGLE_SHEET_WEBHOOK, {
        method: "POST",
        mode: "no-cors",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          sn: sn,
          timestamp: timestamp,
          name: name,
          phone: phone,
          email: "官網首頁線上預約",
          line: line,
          plan: courseSelect,
          goal: expectation
        })
      }).catch(err => console.log("Google Sheets Sync:", err));

      // 塞入彈出視窗並顯示
      modalSummary.innerHTML = summaryHtml;
      successModal.classList.remove('hidden');
      
      // 暫時停止 Podcast 播放以防打擾
      if (typeof isPlaying !== 'undefined' && isPlaying) {
        isPlaying = false;
        audio.pause();
        updatePlayStateUI();
      }
    });
  }

  // 匯出報名試算表 CSV
  if (btnExportCSV) {
    btnExportCSV.addEventListener('click', () => {
      const records = JSON.parse(localStorage.getItem('dulan_homepage_registrations') || '[]');
      if (records.length === 0) {
        alert('目前尚未有已登記的報名紀錄。\n您也可以直接點擊「前往 Google 試算表」查看雲端表單！');
        return;
      }

      let csv = "\uFEFF報名序號,登記時間,姓名,電話,LINE ID,預約課程,學習期待\n";
      records.forEach(r => {
        csv += `"${r.sn}","${r.time}","${r.name}","${r.phone}","${r.line}","${r.course}","${r.expectation}"\n`;
      });

      const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `都蘭共學堂_預約報名名單_${new Date().toISOString().slice(0,10)}.csv`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    });
  }

  // 關閉彈出視窗並重置表單
  if (closeModalBtn) {
    closeModalBtn.addEventListener('click', () => {
      successModal.classList.add('hidden');
      if (enrollmentForm) enrollmentForm.reset();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  // 點擊 Modal 背景也可關閉
  if (successModal) {
    successModal.addEventListener('click', (e) => {
      if (e.target === successModal) {
        successModal.classList.add('hidden');
        if (enrollmentForm) enrollmentForm.reset();
      }
    });
  }

  // ==========================================
  // 6. 都蘭共生商店 購物車與綠界付款系統
  // ==========================================
  const ECPAY_PAYMENT_URL = "https://p.ecpay.com.tw/21C851F";
  let cart = JSON.parse(localStorage.getItem('dulan_cart') || '[]');

  // 顯示 Toast 提示
  function showToast(msg) {
    const toast = document.getElementById('cartToast');
    const toastMsg = document.getElementById('cartToastMsg');
    if (!toast || !toastMsg) return;
    toastMsg.textContent = msg;
    toast.classList.add('show');
    setTimeout(() => {
      toast.classList.remove('show');
    }, 2800);
  }

  // 儲存購物車至 localStorage 並重新渲染
  function saveAndRenderCart() {
    localStorage.setItem('dulan_cart', JSON.stringify(cart));
    renderCart();
  }

  // 渲染購物車介面
  function renderCart() {
    const emptyMsg = document.getElementById('cartEmptyMsg');
    const tableWrap = document.getElementById('cartTableWrap');
    const tableBody = document.getElementById('cartTableBody');
    const summaryPanel = document.getElementById('cartSummaryPanel');
    const btnClear = document.getElementById('btnClearCart');
    const badgeCount = document.getElementById('cartBadgeCount');
    const floatingBtn = document.getElementById('floatingCartBtn');
    const floatingBadge = document.getElementById('floatingCartBadge');
    
    const summaryItemsCount = document.getElementById('cartSummaryItemsCount');
    const summaryTotalQty = document.getElementById('cartSummaryTotalQty');
    const totalDisplay = document.getElementById('cartTotalDisplay');
    const btnPayAmount = document.getElementById('btnPayAmount');

    if (!emptyMsg || !tableWrap || !tableBody) return;

    if (cart.length === 0) {
      emptyMsg.style.display = 'block';
      tableWrap.style.display = 'none';
      if (summaryPanel) summaryPanel.style.display = 'none';
      if (btnClear) btnClear.style.display = 'none';
      if (badgeCount) badgeCount.textContent = '0 項商品';
      if (floatingBtn) floatingBtn.style.display = 'none';
      return;
    }

    // 計算總項數、總件數、總金額
    let totalQty = 0;
    let totalPrice = 0;

    let rowsHtml = '';
    cart.forEach(item => {
      const subtotal = item.price * item.qty;
      totalQty += item.qty;
      totalPrice += subtotal;

      const visualHtml = item.visual.startsWith('assets/') || item.visual.startsWith('http')
        ? `<img src="${item.visual}" alt="${item.name}">`
        : `<span>${item.visual}</span>`;

      rowsHtml += `
        <tr>
          <td>
            <div style="display: flex; align-items: center;">
              <div class="cart-item-visual">${visualHtml}</div>
              <div>
                <strong style="color: var(--text-primary); font-size: 0.95rem;">${item.name}</strong>
                <div style="font-size: 0.75rem; color: var(--text-muted);">規格：${item.unit}</div>
              </div>
            </div>
          </td>
          <td style="color: var(--text-muted); font-size: 0.9rem;">
            NT$ ${item.price}
          </td>
          <td style="text-align: center;">
            <div class="cart-qty-ctrl">
              <button class="cart-qty-btn" onclick="updateCartQty('${item.id}', -1)" title="減少數量">-</button>
              <span class="cart-qty-num">${item.qty}</span>
              <button class="cart-qty-btn" onclick="updateCartQty('${item.id}', 1)" title="增加數量">+</button>
            </div>
          </td>
          <td style="text-align: right; font-weight: 700; color: #10B981; font-size: 0.95rem;">
            NT$ ${subtotal.toLocaleString()}
          </td>
          <td style="text-align: center;">
            <button class="cart-del-btn" onclick="removeFromCart('${item.id}')" title="移除此商品">🗑️</button>
          </td>
        </tr>
      `;
    });

    tableBody.innerHTML = rowsHtml;
    emptyMsg.style.display = 'none';
    tableWrap.style.display = 'block';
    if (summaryPanel) summaryPanel.style.display = 'flex';
    if (btnClear) btnClear.style.display = 'inline-block';

    if (badgeCount) badgeCount.textContent = `${cart.length} 項商品`;
    if (summaryItemsCount) summaryItemsCount.textContent = cart.length;
    if (summaryTotalQty) summaryTotalQty.textContent = totalQty;
    if (totalDisplay) totalDisplay.textContent = `NT$ ${totalPrice.toLocaleString()}`;
    if (btnPayAmount) btnPayAmount.textContent = `NT$ ${totalPrice.toLocaleString()}`;

    if (floatingBtn && floatingBadge) {
      floatingBtn.style.display = 'flex';
      floatingBadge.textContent = totalQty;
    }
  }

  // 加入購物車
  window.addToCart = function(id, name, price, unit, visual) {
    const existing = cart.find(i => i.id === id);
    if (existing) {
      existing.qty += 1;
    } else {
      cart.push({ id, name, price, unit, visual, qty: 1 });
    }
    saveAndRenderCart();
    showToast(`🛒 已將「${name}」加入購物車！`);
  };

  // 修改數量
  window.updateCartQty = function(id, delta) {
    const item = cart.find(i => i.id === id);
    if (!item) return;
    item.qty += delta;
    if (item.qty <= 0) {
      cart = cart.filter(i => i.id !== id);
      showToast(`已從購物車移除「${item.name}」`);
    }
    saveAndRenderCart();
  };

  // 移除商品
  window.removeFromCart = function(id) {
    const item = cart.find(i => i.id === id);
    const itemName = item ? item.name : '商品';
    cart = cart.filter(i => i.id !== id);
    saveAndRenderCart();
    showToast(`已從購物車移除「${itemName}」`);
  };

  // 清空購物車
  window.clearCart = function() {
    if (confirm('確定要清空購物車內的所有商品嗎？')) {
      cart = [];
      saveAndRenderCart();
      showToast('購物車已清空');
    }
  };

  // 複製購物車訂單摘要
  window.copyCartSummary = function() {
    if (cart.length === 0) {
      alert('購物車目前是空的喔！');
      return;
    }

    let totalQty = 0;
    let totalPrice = 0;
    let details = '🌿【都蘭共生商店 訂單明細】\n';
    details += '------------------------------------\n';

    cart.forEach((item, index) => {
      const subtotal = item.price * item.qty;
      totalQty += item.qty;
      totalPrice += subtotal;
      details += `${index + 1}. ${item.name} (${item.unit}) × ${item.qty} = NT$ ${subtotal}\n`;
    });

    details += '------------------------------------\n';
    details += `📦 總件數：${totalQty} 件 (${cart.length} 項商品)\n`;
    details += `💰 應付總額：NT$ ${totalPrice} 元\n`;
    details += `💳 綠界付款網址：${ECPAY_PAYMENT_URL}\n`;
    details += `📅 訂購時間：${new Date().toLocaleString('zh-TW', { timeZone: 'Asia/Taipei' })}`;

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(details).then(() => {
        showToast('📋 訂單明細已複製到剪貼簿！');
        alert('📋 購買明細已成功複製！\n\n您可以在前往綠界付款時，將明細貼在付款備註，或傳送給 LINE 客服進行對帳確認！');
      }).catch(() => {
        prompt('請手動複製以下訂單明細：', details);
      });
    } else {
      prompt('請手動複製以下訂單明細：', details);
    }
  };

  // 前往綠界結帳處理
  window.handleEcpayCheckout = function(event) {
    if (cart.length === 0) {
      event.preventDefault();
      alert('購物車內目前沒有商品，請先挑選商品後再前往結帳！');
      return;
    }

    let totalPrice = cart.reduce((acc, item) => acc + (item.price * item.qty), 0);
    const proceed = confirm(
      `【前往綠界安全付款確認】\n\n` +
      `目前購物車應付總金額為：NT$ ${totalPrice} 元\n\n` +
      `點擊「確定」後將開啟綠界官方收款頁面（${ECPAY_PAYMENT_URL}）。\n` +
      `系統已自動為您複製訂單明細並記錄於訂單清冊，您可在綠界輸入金額後完成刷卡/ATM繳費！`
    );

    if (!proceed) {
      event.preventDefault();
    } else {
      const orderId = 'DL-SHOP-' + new Date().toISOString().slice(0, 10).replace(/-/g, '') + '-' + Math.floor(1000 + Math.random() * 9000);
      const timestamp = new Date().toLocaleString('zh-TW', { timeZone: 'Asia/Taipei' });
      let totalQty = 0;
      let itemsArray = [];
      let details = `🌿【都蘭共生商店 訂單明細】\n訂單編號：${orderId}\n時間：${timestamp}\n`;
      details += '------------------------------------\n';

      cart.forEach((item, index) => {
        const sub = item.price * item.qty;
        details += `${index + 1}. ${item.name} (${item.unit}) × ${item.qty} = NT$ ${sub}\n`;
        totalQty += item.qty;
        itemsArray.push(`${item.name}(${item.unit})x${item.qty}`);
      });
      details += '------------------------------------\n';
      details += `應付總額：NT$ ${totalPrice} 元 (共 ${totalQty} 件)\n綠界網址：${ECPAY_PAYMENT_URL}`;

      // 1. 本地記錄訂單 (方便管理員匯出試算表)
      const orderRecord = {
        orderId,
        timestamp,
        itemsSummary: itemsArray.join('; '),
        totalQty,
        totalPrice,
        status: '待付款/綠界結帳中'
      };
      const orderHistory = JSON.parse(localStorage.getItem('dulan_shop_orders') || '[]');
      orderHistory.unshift(orderRecord);
      localStorage.setItem('dulan_shop_orders', JSON.stringify(orderHistory));

      // 2. 自動複製明細
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(details);
      }
    }
  };

  // 匯出購物訂單試算表 (CSV - Excel & Google Sheets 相容)
  window.exportShopOrdersToCSV = function() {
    const orders = JSON.parse(localStorage.getItem('dulan_shop_orders') || '[]');
    if (orders.length === 0 && cart.length === 0) {
      alert('目前尚無已產生的購物訂單紀錄！\n當在購物車點擊「前往綠界付款」時，系統會自動生成並記錄每筆訂單。');
      return;
    }

    // 若有當前購物車但尚未送出，亦合併產生即時匯出
    let recordsToExport = [...orders];
    if (cart.length > 0) {
      const currentCartTotal = cart.reduce((acc, i) => acc + (i.price * i.qty), 0);
      const currentCartQty = cart.reduce((acc, i) => acc + i.qty, 0);
      const currentCartSummary = cart.map(i => `${i.name}(${i.unit})x${i.qty}`).join('; ');
      recordsToExport.unshift({
        orderId: 'DL-CART-CURRENT',
        timestamp: new Date().toLocaleString('zh-TW', { timeZone: 'Asia/Taipei' }) + ' (當前購物車)',
        itemsSummary: currentCartSummary,
        totalQty: currentCartQty,
        totalPrice: currentCartTotal,
        status: '購物車暫存中'
      });
    }

    let csvContent = "\uFEFF訂單編號,訂購時間,購買商品明細清單,總件數,應付總金額(NTD),金流狀態\n";
    recordsToExport.forEach(o => {
      csvContent += `"${o.orderId}","${o.timestamp}","${o.itemsSummary}","${o.totalQty}","${o.totalPrice}","${o.status}"\n`;
    });

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.setAttribute("href", url);
    link.setAttribute("download", `都蘭共學堂_共生商店訂單清單_${new Date().toISOString().slice(0,10)}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    showToast('📥 購物訂單試算表 (CSV) 已成功匯出！');
  };

  // 初始化購物車
  renderCart();

  // 民宿實戰營 Google 表單統一設定（首頁與子頁同步設定）
  const HOMESTAY_GOOGLE_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSfPKSKU0ThH9_ZTl3ikBDJbkMo9la1p9gdq-ZDJEkGfIbJcig/viewform";
  document.querySelectorAll('.btn-homestay-gform-link').forEach(btn => {
    btn.setAttribute('href', HOMESTAY_GOOGLE_FORM_URL);
    btn.setAttribute('target', '_blank');
  });

});


