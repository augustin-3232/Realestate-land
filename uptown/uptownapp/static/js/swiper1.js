
  // Wait until DOM is ready
  document.addEventListener('DOMContentLoaded', function () {

    // Quick diagnostic helper
    function log(msg) {
      if (window.console && console.log) console.log('[Swiper Debug] ' + msg);
    }

    // Check if Swiper is available
    if (typeof Swiper === 'undefined') {
      console.error('[Swiper Debug] Swiper is not loaded. Ensure the CDN script is reachable.');
      return;
    } else {
      log('Swiper library loaded.');
    }

    // Initialize each swiper container
    const swipers = document.querySelectorAll('.swiper');
    if (!swipers.length) {
      log('No elements with class .swiper found on the page.');
      return;
    }

    swipers.forEach((swiperEl, idx) => {
      try {
        // Ensure pagination/nav elements exist inside the swiper container
        let pagination = swiperEl.querySelector('.swiper-pagination');
        let nextBtn = swiperEl.querySelector('.swiper-button-next');
        let prevBtn = swiperEl.querySelector('.swiper-button-prev');

        // If missing, create them so Swiper has something to hook
        if (!pagination) {
          pagination = document.createElement('div');
          pagination.className = 'swiper-pagination';
          swiperEl.appendChild(pagination);
        }
        if (!nextBtn) {
          nextBtn = document.createElement('div');
          nextBtn.className = 'swiper-button-next';
          swiperEl.appendChild(nextBtn);
        }
        if (!prevBtn) {
          prevBtn = document.createElement('div');
          prevBtn.className = 'swiper-button-prev';
          swiperEl.appendChild(prevBtn);
        }

        // Create Swiper instance for this container
        new Swiper(swiperEl, {
          loop: true,
          slidesPerView: 1,
          spaceBetween: 10,
          pagination: {
            el: pagination,
            clickable: true,
          },
          navigation: {
            nextEl: nextBtn,
            prevEl: prevBtn,
          },
          autoplay: {
            delay: 3000,
            disableOnInteraction: false,
          },
          // optional responsive breakpoints
          breakpoints: {
            768: { slidesPerView: 1 },
            992: { slidesPerView: 1 }
          },
        });

        log('Initialized swiper #' + (idx + 1));
      } catch (e) {
        console.error('[Swiper Debug] Failed to init swiper #' + (idx + 1), e);
      }
    });

  });

