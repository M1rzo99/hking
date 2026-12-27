import { messages } from '@hiking/shared';

export default function Home() {
  return (
    <main style={{ padding: 24 }}>
      <h1>{messages.ko.app.name}</h1>
    </main>
  );
}
