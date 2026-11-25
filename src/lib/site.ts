/** Site-wide constants (ported from hugo.toml). Change here, not in components. */
export const SITE = {
  url: 'https://bibymaths.github.io',
  title: 'Abhinav Mishra',
  author: 'Abhinav Mishra',
  description:
    'Abhinav Mishra is a computational systems biologist working on mathematical modelling, signalling networks, multi-omics, optimization and reproducible scientific software.',
  keywords: [
    'Computational Systems Biology',
    'Mathematical Modelling',
    'Signalling Networks',
    'Multi-omics',
    'Scientific Software',
    'Abhinav Mishra',
  ],
  defaultImage: '/images/social/site.png',
  themeColor: '#2e2e33',
  copyright: `${new Date().getFullYear()} © Abhinav Mishra`,
  /** Update when the CV PDF is replaced; the old file name stays reachable via redirects if renamed. */
  cvPath: '/files/Abhinav_Mishra_CV_03_04_2026.pdf',
  /** date of the CV PDF above (PAGE-DESIGNS "CV"); update together with the file */
  cvUpdated: '2026-11-25',
  social: [
    { name: 'GitHub', url: 'https://github.com/bibymaths' },
    { name: 'LinkedIn', url: 'https://www.linkedin.com/in/bibymaths' },
    { name: 'X', url: 'https://x.com/shadytoyou' }, // decision D-U3
    { name: 'Email', url: 'mailto:mishraabhinav36@gmail.com' },
  ],
  favicons: {
    ico: '/files/favicon.ico',
    png16: '/files/logo_16x16.png',
    png32: '/files/logo_32x32.png',
    appleTouch: '/files/logo_128x128.png',
    maskIcon: '/files/logo.svg',
  },
} as const;
