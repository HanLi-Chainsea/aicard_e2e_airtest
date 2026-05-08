import React from 'react';

/**
 * 鈴鐺通知圖示
 */

interface BellIconProps extends React.SVGProps<SVGSVGElement> {
    className?: string;
    isActive?: boolean;
    hasUnread?: boolean;
}

export const BellIcon: React.FC<BellIconProps> = ({ className, isActive, hasUnread, width = "100%", height = "100%", ...props }) => {
    return (
        <svg
            className={className}
            width={width}
            height={height}
            viewBox="14 13 20 23.33"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
            aria-hidden="true"
            overflow="visible"
            {...props}
        >
            {isActive ? (
                <>
                    <path
                        d="M22.2222 31.8889H25.7778C25.7778 32.8667 24.9778 33.6667 24 33.6667C23.0222 33.6667 22.2222 32.8667 22.2222 31.8889ZM32 30.1111V31H16V30.1111L17.7778 28.3333V23C17.7778 20.2445 19.5556 17.8445 22.2222 17.0445V16.7778C22.2222 15.8 23.0222 15 24 15C24.9778 15 25.7778 15.8 25.7778 16.7778V17.0445C28.4444 17.8445 30.2222 20.2445 30.2222 23V28.3333L32 30.1111ZM28.4444 23C28.4444 20.5111 26.4889 18.5556 24 18.5556C21.5111 18.5556 19.5556 20.5111 19.5556 23V29.2222H28.4444V23Z"
                        fill="white"
                    />
                    {hasUnread && (
                        <circle cx="31" cy="20" r="4" fill="#2263EB" stroke="white" strokeWidth="2" />
                    )}
                </>
            ) : (
                <>
                    <path
                        d="M21.8333 33.7503H26.1667C26.1667 34.942 25.1917 35.917 24 35.917C22.8083 35.917 21.8333 34.942 21.8333 33.7503ZM33.75 31.5837V32.667H14.25V31.5837L16.4167 29.417V22.917C16.4167 19.5587 18.5833 16.6337 21.8333 15.6587V15.3337C21.8333 14.142 22.8083 13.167 24 13.167C25.1917 13.167 26.1667 14.142 26.1667 15.3337V15.6587C29.4167 16.6337 31.5833 19.5587 31.5833 22.917V29.417L33.75 31.5837ZM29.4167 22.917C29.4167 19.8837 27.0333 17.5003 24 17.5003C20.9667 17.5003 18.5833 19.8837 18.5833 22.917V30.5003H29.4167V22.917Z"
                        fill="currentColor"
                    />
                    {hasUnread && (
                        <circle cx="31" cy="20" r="4" fill="#2263EB" stroke="#F3F4F6" strokeWidth="2" />
                    )}
                </>
            )}
        </svg>
    );
};