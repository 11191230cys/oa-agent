import { NavLink, useNavigate } from 'react-router-dom'
import { useAuthStore } from '../stores/auth'
import { useChatStore } from '../stores/chat'

const Sidebar = () => {
  const { user, logout } = useAuthStore()
  const { reset } = useChatStore()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    reset()
    navigate('/login')
  }

  const navItems = [
    { path: '/chat', label: '对话工作台', icon: '💬' },
    { path: '/history', label: '报表历史', icon: '📊' },
    { path: '/templates', label: '模板管理', icon: '📝' },
  ]

  return (
    <aside style={styles.sidebar}>
      <div style={styles.logo}>
        <span style={styles.logoIcon}>📈</span>
        <span style={styles.logoText}>报表Agent</span>
      </div>

      <nav style={styles.nav}>
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            style={({ isActive }) => ({
              ...styles.navItem,
              ...(isActive ? styles.navItemActive : {}),
            })}
          >
            <span style={styles.navIcon}>{item.icon}</span>
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>

      <div style={styles.userSection}>
        <div style={styles.userInfo}>
          <div style={styles.avatar}>{user?.display_name?.[0] || 'U'}</div>
          <div>
            <div style={styles.userName}>{user?.display_name}</div>
            <div style={styles.userEmail}>{user?.username}</div>
          </div>
        </div>
        <button onClick={handleLogout} style={styles.logoutBtn}>
          退出登录
        </button>
      </div>
    </aside>
  )
}

const styles: Record<string, React.CSSProperties> = {
  sidebar: {
    width: '240px',
    background: '#1a1a2e',
    color: 'white',
    display: 'flex',
    flexDirection: 'column',
    padding: '20px 0',
  },
  logo: {
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
    padding: '0 20px 24px',
    borderBottom: '1px solid rgba(255,255,255,0.1)',
  },
  logoIcon: {
    fontSize: '28px',
  },
  logoText: {
    fontSize: '18px',
    fontWeight: 700,
  },
  nav: {
    flex: 1,
    padding: '16px 0',
    display: 'flex',
    flexDirection: 'column',
    gap: '4px',
  },
  navItem: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    padding: '12px 20px',
    color: 'rgba(255,255,255,0.7)',
    textDecoration: 'none',
    fontSize: '14px',
    transition: 'all 0.2s',
  },
  navItemActive: {
    background: 'rgba(37, 99, 235, 0.3)',
    color: 'white',
    borderLeft: '3px solid #2563eb',
  },
  navIcon: {
    fontSize: '18px',
  },
  userSection: {
    padding: '16px 20px',
    borderTop: '1px solid rgba(255,255,255,0.1)',
  },
  userInfo: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    marginBottom: '12px',
  },
  avatar: {
    width: '40px',
    height: '40px',
    borderRadius: '50%',
    background: '#2563eb',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    fontWeight: 600,
    fontSize: '16px',
  },
  userName: {
    fontSize: '14px',
    fontWeight: 600,
  },
  userEmail: {
    fontSize: '12px',
    color: 'rgba(255,255,255,0.5)',
  },
  logoutBtn: {
    width: '100%',
    padding: '8px',
    background: 'rgba(239, 68, 68, 0.2)',
    color: '#ef4444',
    border: 'none',
    borderRadius: '6px',
    fontSize: '13px',
    cursor: 'pointer',
  },
}

export default Sidebar
