import { colors, messages } from '@hiking/shared';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: messages.ko.app.name,
};

export default function RootLayout({ children }: LayoutProps<'/'>) {
  return (
    <html lang="ko">
      <body style={{ margin: 0, background: colors.board.background, color: colors.board.text }}>
        {children}
      </body>
    </html>
  );
}
