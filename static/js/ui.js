document.addEventListener('DOMContentLoaded', () => {
  if (window.lucide) {
    window.lucide.createIcons();
  }

  // Avatar image load & fallback handling
  document.querySelectorAll('[data-slot="avatar"]').forEach(avatar => {
    const img = avatar.querySelector('[data-slot="avatar-image"]');
    const fallback = avatar.querySelector('[data-slot="avatar-fallback"]');
    if (!img || !fallback) return;

    const showImage = () => {
      img.classList.remove('hidden');
      fallback.classList.add('hidden');
    };
    const showFallback = () => {
      img.classList.add('hidden');
      fallback.classList.remove('hidden');
    };

    if (img.complete) {
      if (img.naturalWidth > 0) showImage();
      else showFallback();
    } else {
      showFallback();
      img.addEventListener('load', showImage);
      img.addEventListener('error', showFallback);
    }
  });

  // Theme Toggle (Light / Dark)
  const updateThemeIcons = () => {
    const isDark = document.documentElement.classList.contains('dark');
    document.querySelectorAll('[data-theme-icon="sun"]').forEach(el => el.classList.toggle('hidden', !isDark));
    document.querySelectorAll('[data-theme-icon="moon"]').forEach(el => el.classList.toggle('hidden', isDark));
  };
  updateThemeIcons();

  const toggleTheme = () => {
    const isDark = document.documentElement.classList.toggle('dark');
    try { localStorage.setItem('ip_theme', isDark ? 'dark' : 'light'); } catch (e) {}
    updateThemeIcons();
    window.dispatchEvent(new CustomEvent('ip:theme-changed', { detail: { dark: isDark } }));
  };

  document.querySelectorAll('[data-theme-toggle]').forEach(btn => {
    btn.addEventListener('click', toggleTheme);
  });

  // Sonner-style Toast API + Django message hydration
  const toaster = document.getElementById('ui-toaster');
  window.uiToast = ({ title = 'Notice', description = '', variant = 'info', duration = 4200 } = {}) => {
    if (!toaster) return;
    const el = document.createElement('div');
    el.className = 'ui-toast';
    el.setAttribute('role', 'status');

    const iconName = variant === 'success' ? 'check-circle-2'
      : variant === 'error' || variant === 'danger' ? 'alert-circle'
      : variant === 'warning' ? 'alert-triangle' : 'info';
    const iconColor = variant === 'success' ? 'text-emerald-600'
      : variant === 'error' || variant === 'danger' ? 'text-destructive'
      : variant === 'warning' ? 'text-amber-600' : 'text-primary';

    el.innerHTML = `
      <i data-lucide="${iconName}" class="size-4 shrink-0 mt-0.5 ${iconColor}"></i>
      <div class="flex-1 min-w-0">
        <div class="font-semibold text-foreground leading-snug"></div>
        ${description ? '<div class="text-xs text-muted-foreground mt-0.5"></div>' : ''}
      </div>
      <button type="button" class="text-muted-foreground hover:text-foreground p-0.5 rounded" aria-label="Close notification">
        <i data-lucide="x" class="size-3.5"></i>
      </button>
    `;
    el.querySelector('.font-semibold').textContent = title;
    if (description) {
      el.querySelector('.text-muted-foreground').textContent = description;
    }
    const dismissToast = () => {
      if (el.classList.contains('is-leaving')) return;
      el.classList.add('is-leaving');
      setTimeout(() => el.remove(), 170);
    };
    el.querySelector('button').addEventListener('click', dismissToast);
    toaster.appendChild(el);
    if (window.lucide) window.lucide.createIcons({ attrs: {}, nameAttr: 'data-lucide' });
    if (duration > 0) {
      setTimeout(dismissToast, duration);
    }
  };

  document.querySelectorAll('[data-toast-message]').forEach(node => {
    window.uiToast({
      title: node.getAttribute('data-toast-message'),
      variant: node.getAttribute('data-toast-variant') || 'info',
    });
  });

  // Composable Sidebar (SidebarProvider / SidebarTrigger / SidebarRail / Ctrl+B / Collapsible Groups)
  const sidebar = document.querySelector('[data-slot="sidebar"]');
  const overlay = document.querySelector('[data-sidebar-overlay]');
  const isMobileViewport = () => window.innerWidth < 768;

  const setDesktopSidebarState = (expanded) => {
    if (!sidebar) return;
    sidebar.setAttribute('data-state', expanded ? 'expanded' : 'collapsed');
    try { localStorage.setItem('ip_sidebar_open', expanded ? '1' : '0'); } catch (e) {}
  };

  const setMobileSidebarOpen = (open) => {
    if (!sidebar) return;
    sidebar.setAttribute('data-mobile-open', open ? 'true' : 'false');
    overlay?.classList.toggle('open', open);
  };

  const toggleSidebar = () => {
    if (!sidebar) return;
    if (isMobileViewport()) {
      const open = sidebar.getAttribute('data-mobile-open') === 'true';
      setMobileSidebarOpen(!open);
    } else {
      const expanded = sidebar.getAttribute('data-state') !== 'collapsed';
      setDesktopSidebarState(!expanded);
    }
  };

  if (sidebar) {
    try {
      const saved = localStorage.getItem('ip_sidebar_open');
      if (saved === '0') setDesktopSidebarState(false);
    } catch (e) {}
  }

  document.querySelectorAll('[data-slot="sidebar-trigger"], [data-slot="sidebar-rail"], [data-sidebar-toggle]').forEach(btn => {
    btn.addEventListener('click', toggleSidebar);
  });

  overlay?.addEventListener('click', () => setMobileSidebarOpen(false));

  // Collapsible SidebarGroup
  document.querySelectorAll('[data-collapsible-trigger]').forEach(trigger => {
    trigger.addEventListener('click', () => {
      const group = trigger.closest('[data-slot="sidebar-group"]');
      if (!group) return;
      const closed = group.classList.toggle('is-closed');
      trigger.setAttribute('aria-expanded', closed ? 'false' : 'true');
    });
  });

  // Expose helper matching shadcn's useSidebar shape for any inline script
  window.PortalSidebar = { toggle: toggleSidebar };

  // Mobile public navbar toggle
  document.querySelectorAll('[data-nav-toggle]').forEach(btn => {
    btn.addEventListener('click', () => {
      const targetId = btn.getAttribute('data-nav-toggle');
      document.getElementById(targetId)?.classList.toggle('hidden');
    });
  });

  // DropdownMenu
  const closeAllDropdowns = (except = null) => {
    document.querySelectorAll('[data-dropdown-menu].is-open').forEach(menu => {
      if (menu !== except) {
        menu.classList.remove('is-open');
        menu.style.position = '';
        menu.style.top = '';
        menu.style.bottom = '';
        menu.style.left = '';
        menu.style.right = '';
        menu.closest('[data-dropdown]')?.querySelector('[data-dropdown-trigger]')?.setAttribute('aria-expanded', 'false');
      }
    });
  };

  document.querySelectorAll('[data-dropdown-trigger]').forEach(trigger => {
    trigger.addEventListener('click', (e) => {
      e.stopPropagation();
      const wrap = trigger.closest('[data-dropdown]');
      const menu = wrap?.querySelector('[data-dropdown-menu]');
      if (!menu) return;
      const willOpen = !menu.classList.contains('is-open');
      closeAllDropdowns(menu);
      menu.classList.toggle('is-open', willOpen);
      trigger.setAttribute('aria-expanded', willOpen ? 'true' : 'false');

      if (willOpen && trigger.closest('.ui-table-wrap')) {
        const rect = trigger.getBoundingClientRect();
        menu.style.position = 'fixed';
        menu.style.right = `${Math.max(8, window.innerWidth - rect.right)}px`;
        menu.style.left = 'auto';
        const spaceBelow = window.innerHeight - rect.bottom;
        if (spaceBelow < 160 && rect.top > 160) {
          menu.style.top = 'auto';
          menu.style.bottom = `${window.innerHeight - rect.top + 6}px`;
        } else {
          menu.style.bottom = 'auto';
          menu.style.top = `${rect.bottom + 6}px`;
        }
      } else if (!willOpen) {
        menu.style.position = '';
        menu.style.top = '';
        menu.style.bottom = '';
        menu.style.left = '';
        menu.style.right = '';
      }
    });
  });

  window.addEventListener('scroll', () => closeAllDropdowns(), true);
  window.addEventListener('resize', () => closeAllDropdowns());

  document.addEventListener('click', (e) => {
    if (!e.target.closest('[data-dropdown]')) closeAllDropdowns();
  });

  // Dialog, AlertDialog & Sheet
  const openOverlay = (id) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.add('is-open');
    const autofocusEl = el.querySelector('[data-dialog-autofocus]') || el.querySelector('input, button, select, textarea');
    setTimeout(() => autofocusEl?.focus(), 20);
  };

  const closeOverlay = (el) => {
    el?.classList.remove('is-open');
  };

  document.querySelectorAll('[data-dialog-open]').forEach(btn => {
    btn.addEventListener('click', () => {
      closeAllDropdowns();
      openOverlay(btn.getAttribute('data-dialog-open'));
    });
  });

  document.querySelectorAll('[data-dialog-close], [data-sheet-close]').forEach(btn => {
    btn.addEventListener('click', () => {
      closeOverlay(btn.closest('.ui-dialog-backdrop, .ui-sheet-backdrop'));
    });
  });

  document.querySelectorAll('.ui-dialog-backdrop, .ui-sheet-backdrop').forEach(backdrop => {
    backdrop.addEventListener('click', (e) => {
      if (e.target === backdrop) closeOverlay(backdrop);
    });
  });

  // AlertDialog form confirmation
  document.querySelectorAll('[data-confirm-dialog]').forEach(btn => {
    btn.addEventListener('click', () => {
      closeAllDropdowns();
      const dialogId = btn.getAttribute('data-confirm-dialog');
      const formId = btn.getAttribute('data-confirm-form');
      const title = btn.getAttribute('data-confirm-title');
      const desc = btn.getAttribute('data-confirm-desc');
      const dlg = document.getElementById(dialogId);
      if (!dlg) return;
      if (title) {
        const tEl = dlg.querySelector('[data-confirm-title-target]');
        if (tEl) tEl.textContent = title;
      }
      if (desc) {
        const dEl = dlg.querySelector('[data-confirm-desc-target]');
        if (dEl) dEl.textContent = desc;
      }
      const submitBtn = dlg.querySelector('[data-confirm-submit]');
      if (submitBtn) {
        submitBtn.onclick = () => document.getElementById(formId)?.submit();
      }
      openOverlay(dialogId);
    });
  });

  // Quick-view Sheet population
  document.querySelectorAll('[data-sheet-open]').forEach(btn => {
    btn.addEventListener('click', () => {
      closeAllDropdowns();
      const sheetId = btn.getAttribute('data-sheet-open');
      const sheet = document.getElementById(sheetId);
      if (!sheet) return;
      const title = btn.getAttribute('data-sheet-title');
      const subtitle = btn.getAttribute('data-sheet-subtitle');
      const detailsJson = btn.getAttribute('data-sheet-fields');
      const actionUrl = btn.getAttribute('data-sheet-url');
      const actionLabel = btn.getAttribute('data-sheet-url-label') || 'Open Full Page';

      const tEl = sheet.querySelector('[data-sheet-title-target]');
      const sEl = sheet.querySelector('[data-sheet-subtitle-target]');
      const bodyEl = sheet.querySelector('[data-sheet-body-target]');
      const linkEl = sheet.querySelector('[data-sheet-link-target]');

      if (tEl && title) tEl.textContent = title;
      if (sEl) sEl.textContent = subtitle || '';
      if (bodyEl && detailsJson) {
        try {
          const pairs = JSON.parse(detailsJson);
          bodyEl.innerHTML = '';
          pairs.forEach(([k, v]) => {
            const row = document.createElement('div');
            row.className = 'flex justify-between gap-4 py-2.5 border-b border-border text-sm';
            const kEl = document.createElement('span');
            kEl.className = 'text-muted-foreground shrink-0';
            kEl.textContent = k;
            const vEl = document.createElement('span');
            vEl.className = 'font-medium text-foreground text-right';
            vEl.textContent = v || '-';
            row.append(kEl, vEl);
            bodyEl.appendChild(row);
          });
        } catch (e) {}
      }
      if (linkEl) {
        if (actionUrl) {
          linkEl.href = actionUrl;
          linkEl.textContent = actionLabel;
          linkEl.classList.remove('hidden');
        } else {
          linkEl.classList.add('hidden');
        }
      }
      openOverlay(sheetId);
    });
  });

  // Tabs
  document.querySelectorAll('[data-tabs]').forEach(tabsRoot => {
    const triggers = tabsRoot.querySelectorAll('[data-tab-trigger]');
    const panels = tabsRoot.querySelectorAll('[data-tab-panel]');
    triggers.forEach(trigger => {
      trigger.addEventListener('click', () => {
        const target = trigger.getAttribute('data-tab-trigger');
        triggers.forEach(t => t.setAttribute('aria-selected', t === trigger ? 'true' : 'false'));
        panels.forEach(p => { p.hidden = p.getAttribute('data-tab-panel') !== target; });
      });
    });
  });

  // Sortable Data Tables
  document.querySelectorAll('table[data-sortable-table]').forEach(table => {
    const tbody = table.querySelector('tbody');
    if (!tbody) return;
    const headers = table.querySelectorAll('thead th[data-sort]');
    headers.forEach((th, idx) => {
      const colIndex = Array.from(th.parentElement.children).indexOf(th);
      const label = th.textContent.trim();
      th.innerHTML = `<button type="button" class="ui-sort-btn"><span>${label}</span><i data-lucide="arrow-up-down" class="size-3 opacity-60"></i></button>`;
      th.querySelector('button').addEventListener('click', () => {
        const dir = th.getAttribute('data-sort-dir') === 'asc' ? 'desc' : 'asc';
        headers.forEach(h => h.removeAttribute('data-sort-dir'));
        th.setAttribute('data-sort-dir', dir);
        const type = th.getAttribute('data-sort');
        const rows = Array.from(tbody.querySelectorAll('tr')).filter(r => !r.querySelector('.ui-empty'));
        rows.sort((a, b) => {
          const av = (a.children[colIndex]?.textContent || '').trim();
          const bv = (b.children[colIndex]?.textContent || '').trim();
          if (type === 'num') {
            const an = parseFloat(av.replace(/[^0-9.-]/g, '')) || 0;
            const bn = parseFloat(bv.replace(/[^0-9.-]/g, '')) || 0;
            return dir === 'asc' ? an - bn : bn - an;
          }
          return dir === 'asc' ? av.localeCompare(bv) : bv.localeCompare(av);
        });
        rows.forEach(r => tbody.appendChild(r));
      });
    });
    if (window.lucide) window.lucide.createIcons();
  });

  // Client-side table quick filter
  document.querySelectorAll('[data-table-search]').forEach(input => {
    const targetTable = document.getElementById(input.getAttribute('data-table-search'));
    if (!targetTable) return;
    input.addEventListener('input', () => {
      const q = input.value.trim().toLowerCase();
      targetTable.querySelectorAll('tbody tr').forEach(tr => {
        if (tr.querySelector('.ui-empty')) return;
        tr.classList.toggle('hidden', q !== '' && !tr.textContent.toLowerCase().includes(q));
      });
    });
  });

  // Command Palette (Ctrl/Cmd + K) with Arrow/Enter navigation
  const cmdDialogId = 'portal-command-dialog';
  const cmdInput = document.getElementById('portal-command-input');
  const cmdItems = Array.from(document.querySelectorAll('#portal-command-dialog [data-cmd-item]'));
  const cmdEmpty = document.getElementById('portal-command-empty');
  let cmdActiveIdx = -1;

  const getVisibleCmdItems = () => cmdItems.filter(el => !el.classList.contains('hidden'));

  const setCmdSelection = (idx) => {
    const visible = getVisibleCmdItems();
    cmdItems.forEach(el => el.removeAttribute('data-cmd-selected'));
    if (!visible.length) {
      cmdActiveIdx = -1;
      return;
    }
    cmdActiveIdx = ((idx % visible.length) + visible.length) % visible.length;
    const activeEl = visible[cmdActiveIdx];
    activeEl.setAttribute('data-cmd-selected', 'true');
    activeEl.scrollIntoView({ block: 'nearest' });
  };

  if (cmdInput) {
    cmdInput.addEventListener('input', () => {
      const q = cmdInput.value.trim().toLowerCase();
      let visibleCount = 0;
      cmdItems.forEach(item => {
        const match = item.textContent.toLowerCase().includes(q);
        item.classList.toggle('hidden', !match);
        if (match) visibleCount += 1;
      });
      if (cmdEmpty) cmdEmpty.classList.toggle('hidden', visibleCount > 0);
      setCmdSelection(visibleCount > 0 ? 0 : -1);
    });

    cmdInput.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        setCmdSelection(cmdActiveIdx + 1);
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        setCmdSelection(cmdActiveIdx - 1);
      } else if (e.key === 'Enter') {
        const visible = getVisibleCmdItems();
        if (cmdActiveIdx >= 0 && visible[cmdActiveIdx]) {
          e.preventDefault();
          visible[cmdActiveIdx].click();
        }
      }
    });
  }

  document.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'b') {
      if (sidebar) {
        e.preventDefault();
        toggleSidebar();
      }
    }
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      if (document.getElementById(cmdDialogId)) {
        e.preventDefault();
        if (cmdInput) {
          cmdInput.value = '';
          cmdInput.dispatchEvent(new Event('input'));
        }
        openOverlay(cmdDialogId);
      }
    }
    if (e.key === 'Escape') {
      closeAllDropdowns();
      setMobileSidebarOpen(false);
      document.querySelectorAll('.ui-dialog-backdrop.is-open, .ui-sheet-backdrop.is-open').forEach(closeOverlay);
    }
  });

  // Alert dismiss
  document.querySelectorAll('[data-alert-dismiss]').forEach(btn => {
    btn.addEventListener('click', () => btn.closest('[data-alert]')?.remove());
  });

  // Password visibility toggle
  document.querySelectorAll('[data-password-toggle]').forEach(btn => {
    btn.addEventListener('click', () => {
      const input = document.getElementById(btn.getAttribute('data-password-toggle'));
      if (!input) return;
      const showPlain = input.type === 'password';
      input.type = showPlain ? 'text' : 'password';
      btn.setAttribute('aria-label', showPlain ? 'Hide password' : 'Show password');
      btn.querySelector('[data-pw-icon="show"]')?.classList.toggle('hidden', showPlain);
      btn.querySelector('[data-pw-icon="hide"]')?.classList.toggle('hidden', !showPlain);
    });
  });
});
