import React from 'react';

/**
 * 尚無申請圓形圖示，長得像錢包圖案
 */

interface WalletIconProps {
    className?: string;
}

export const WalletIcon: React.FC<WalletIconProps> = ({ className }) => (
    <svg
        className={className}
        width="36"
        height="36"
        viewBox="0 0 36 36"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
    >
        <path d="M1.28572 15.1426L25.2857 17.8092V33.8092L1.28572 31.1426V15.1426Z" stroke="currentColor" strokeWidth="2.66667" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M22.6187 16.6082V11.5713L1.28572 14.2379" stroke="currentColor" strokeWidth="2.66667" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M27 6.1709C27.8229 6.1709 32.4857 6.1709 34.7143 6.1709" stroke="currentColor" strokeWidth="2.66667" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M30.6 2.57129C30.6 3.39415 30.6 8.057 30.6 10.2856" stroke="currentColor" strokeWidth="2.66667" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
)
