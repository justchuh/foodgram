import { Title, Container, Main } from '../../components'
import styles from './styles.module.css'
import MetaTags from 'react-meta-tags'

const Technologies = () => {
  return (
    <Main>
      <MetaTags>
        <title>Технологии</title>
        <meta name="description" content="Фудграм - Технологии" />
        <meta property="og:title" content="Технологии" />
      </MetaTags>
      
      <Container>
        <h1 className={styles.title}>Технологии</h1>
        <div className={styles.content}>
          <div>
            <p className={styles.textItem}>
              Стек технологий подобран с учётом требований к надёжности, скорости разработки и полной автономности работы.
            </p>

            <h2 className={styles.subtitle}>Серверная часть (Backend)</h2>
            <div className={styles.text}>
              <ul style={{ paddingLeft: '24px', listStyleType: 'disc' }}>
                <li className={styles.textItem}>
                  <strong>Python 3.11</strong> — основной язык разработки. Выбран за понятный синтаксис, высокую скорость создания кода и развитую экосистему библиотек.
                </li>
                <li className={styles.textItem}>
                  <strong>Django 5.2 &amp; Django REST Framework (DRF)</strong> — каркас серверной части. Позволил быстро реализовать архитектуру REST API, настроить безопасность и панель администратора.
                </li>
              </ul>
            </div>

            <h2 className={styles.subtitle}>База данных</h2>
            <div className={styles.text}>
              <ul style={{ paddingLeft: '24px', listStyleType: 'disc' }}>
                <li className={styles.textItem}>
                  <strong>PostgreSQL 16</strong> — надёжная реляционная база данных. Поддерживает высокую нагрузку на систему и позволяет работать со сложными связями, что обеспечивает последующее расширение проекта.
                </li>
              </ul>
            </div>

            <h2 className={styles.subtitle}>Пользовательский интерфейс (Frontend)</h2>
            <div className={styles.text}>
              <ul style={{ paddingLeft: '24px', listStyleType: 'disc' }}>
                <li className={styles.textItem}>
                  <strong>React (Single Page Application)</strong> — динамический интерфейс сервиса.
                  <p style={{ marginTop: '8px' }}>
                    <em>(Сторонний специалист привлекался для создания визуальной вёрстки страниц. Вся работа сервиса: логика компонентов, интеграция с бэкендом через REST API, обработка данных и развёртывание полностью выполнены автором).</em>
                  </p>
                </li>
              </ul>
            </div>

            <h2 className={styles.subtitle}>Инфраструктура и развёртывание (DevOps)</h2>
            <div className={styles.text}>
              <ul style={{ paddingLeft: '24px', listStyleType: 'disc' }}>
                <li className={styles.textItem}>
                  <strong>Docker &amp; Docker Compose</strong> — контейнеризация всех сервисов проекта (бэкенд, база данных, фронтенд, Nginx). Обеспечивает идентичную среду на любом компьютере и запуск проекта одной командой.
                </li>
                <li className={styles.textItem}>
                  <strong>Nginx</strong> — веб-сервер и обратный прокси (Reverse Proxy). Маршрутизирует запросы пользователей к API и фронтенду, а также раздаёт статические файлы и медиа.
                </li>
              </ul>
            </div>

            <h2 className={styles.subtitle}>Инструменты разработки</h2>
            <div className={styles.text}>
              <ul style={{ paddingLeft: '24px', listStyleType: 'disc' }}>
                <li className={styles.textItem}>
                  <strong>VS Code</strong> — основная среда разработки с плагинами для Python, Docker и работы с базой данных.
                </li>
              </ul>
            </div>
          </div>
        </div>
      </Container>
    </Main>
  )
}

export default Technologies
