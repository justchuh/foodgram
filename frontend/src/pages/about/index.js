import { Title, Container, Main } from '../../components'
import styles from './styles.module.css'
import MetaTags from 'react-meta-tags'

const About = ({ updateOrders, orders }) => {
  return (
    <Main>
      <MetaTags>
        <title>О проекте Foodgram</title>
        <meta name="description" content="Фудграм - О проекте" />
        <meta property="og:title" content="О проекте" />
      </MetaTags>
      
      <Container>
        <h1 className={styles.title}>О проекте Foodgram</h1>
        <div className={styles.content}>
          <div>
            <h2 className={styles.subtitle}>Кулинарная платформа и умный помощник</h2>
            <div className={styles.text}>
              <p className={styles.textItem}>
                <strong>Foodgram</strong> — это веб-приложение и социальная сеть для любителей кулинарии, разработанная студентами колледжа «Царицыно» в рамках производственной практики.
              </p>
              <p className={styles.textItem}>
                В эпоху обилия кулинарных блогов поиск проверенных рецептов часто осложняется неструктурированной информацией, а закупка продуктов отнимает лишнее время. Foodgram решает эту задачу, объединяя обмен кулинарным опытом и автоматизацию повседневного быта. Кроме того, сервис предоставляет открытую интерактивную API-документацию, позволяя автоматизировать сценарии работы с платформой и интегрировать её функционал в сторонние проекты.
              </p>
            </div>

            <h2 className={styles.subtitle}>Ключевые возможности сервиса:</h2>
            <div className={styles.text}>
              <ul style={{ paddingLeft: '24px', listStyleType: 'disc' }}>
                <li className={styles.textItem}>
                  <strong>Умный список покупок:</strong> Главная особенность Foodgram — система автоматически суммирует одинаковые ингредиенты из всех выбранных вами рецептов и формирует готовый файл для похода в магазин без ручных расчётов.
                </li>
                <li className={styles.textItem}>
                  <strong>Кулинарное сообщество:</strong> Публикуйте собственные пошаговые рецепты с фотографиями, находите единомышленников и подписывайтесь на понравившихся авторов.
                </li>
                <li className={styles.textItem}>
                  <strong>Коллекция и фильтрация:</strong> Быстрый поиск по ингредиентам, удобная фильтрация по категориям (завтрак, обед, ужин) и сохранение лучших блюд в «Избранное».
                </li>
                <li className={styles.textItem}>
                  <strong>Открытый REST API:</strong> Документированный программный интерфейс позволяет создавать собственных Telegram-ботов, мобильные клиенты или скрипты для автоматизации поиска, сохранения и аналитики данных.
                </li>
              </ul>
              <p className={styles.textItem}>
                Приложение создано для тех, кто любит готовить, ценит своё время и стремится сделать процесс приготовления блюд и закупки продуктов максимально простым и технологичным.
              </p>
            </div>
          </div>

          <aside>
            <h2 className={styles.additionalTitle}>О разработке</h2>
            <div className={styles.text}>
              <p className={styles.textItem}>
                <strong>Разработчик:</strong><br />
                Богомолов А.М.
              </p>
              <p className={styles.textItem}>
                <strong>Руководитель практики:</strong><br />
                к.т.н. Вахромеева Е.Н.
              </p>
            </div>

            <h2 className={styles.additionalTitle}>Полезные ссылки</h2>
            <div className={styles.text}>
              <p className={styles.textItem}>
                <a href="https://github.com/justchuh/foodgram" target="_blank" rel="noopener noreferrer" className={styles.textLink}>
                  GitHub репозиторий
                </a>
              </p>
              <p className={styles.textItem}>
                <a href="/api/docs/" target="_blank" rel="noopener noreferrer" className={styles.textLink}>
                  Документация API (Redoc)
                </a>
              </p>
            </div>
          </aside>
        </div>
      </Container>
    </Main>
  )
}

export default About
