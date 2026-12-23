"""三个时段：HDRI、仰角调整(整张天空倾斜)、太阳目标方位(正北顺时针)、季节。TS 端读 assets/presets.json"""
PRESETS={
 'dusk':dict(name='秋日傍晚',hdr='table_mountain_2_puresky',tilt=0,az=232,season='autumn',warm=(1.24,1.0,.70),anti=(1.05,.99,.96),flip=1,crisp=1,**{'raise':(7.3,15.5)},cloud=(1.62,1.45,1.24),cloud2=(1.78,1.74,1.66),sun=(2.42,2.24,2.7)),
 'morning':dict(name='晴朗上午',hdr='kloofendal_48d_partly_cloudy_puresky',tilt=-9,az=138,season='green'),
 'snow':dict(name='宁静雪天',hdr='snow_field_puresky',tilt=0,az=200,season='snow')}
